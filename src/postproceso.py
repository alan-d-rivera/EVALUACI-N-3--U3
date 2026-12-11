"""Postproceso automatico desde los CSV de resultados (sin valores pegados)."""
import csv
import json
from pathlib import Path
import matplotlib.pyplot as plt
from malla_2d import crear_malla, fuerzas_superiores
from referencia import referencia

ROOT = Path(__file__).resolve().parents[1]
SALIDAS = ROOT / "salidas"


def _ultimo_archivo(patron):
    candidatos = sorted(SALIDAS.glob(patron))
    if not candidatos:
        raise FileNotFoundError(f"No se encontraron archivos con patron: {patron}")
    return candidatos[-1]


def _leer_ok(csv_path):
    with csv_path.open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("estado") == "ok"]


def generar_verificacion():
    p = json.loads((ROOT / "datos/modelo.json").read_text(encoding="utf-8"))
    apdl_json = _ultimo_archivo("apdl_*/resultados_apdl.json")
    conv_csv = _ultimo_archivo("convergencia_*/resultados.csv")
    param_csv = _ultimo_archivo("parametrico_*/resultados.csv")

    apdl = json.loads(apdl_json.read_text(encoding="utf-8"))
    conv = _leer_ok(conv_csv)
    param = _leer_ok(param_csv)

    filas = []

    def agregar(caso, prueba, valor, ref, tol, unidad, obs):
        diff = abs(float(valor) - float(ref))
        cumple = "SI" if diff <= float(tol) else "NO"
        filas.append({
            "caso": caso,
            "prueba": prueba,
            "valor": f"{float(valor):.6g}",
            "referencia": f"{float(ref):.6g}",
            "tolerancia": f"{float(tol):.6g}",
            "unidad": unidad,
            "cumple": cumple,
            "observacion": obs,
        })

    # 1. Resultante nodal = -q*L y equilibrio de reacciones (M1)
    m1 = next(r for r in conv if r["malla"] == "M1")
    malla1 = crear_malla(int(m1["nx"]), int(m1["nym"]), int(m1["nyc"]), p["L_mm"], p["hm_mm"], p["hc_mm"])
    f_tot = sum(fy for _, fy in fuerzas_superiores(malla1, float(m1["q_N_mm"])))
    qL = float(m1["q_N_mm"]) * float(p["L_mm"])
    agregar("CONV_M1", "resultante_nodal", f_tot, -qL, 1e-6, "N", "Analitica: suma fuerzas superiores = -q*L")

    suma_r = float(m1["RAy_N"]) + float(m1["RBy_N"])
    agregar("CONV_M1", "equilibrio_reacciones", suma_r, qL, 1e-2, "N", "Analitica: RAy + RBy = q*L")

    # 2. APDL vs PyMAPDL en M1 con las mismas entradas
    mapa_apdl = [
        ("u_c_mm", "UMID", "mm", 1e-5),
        ("RAy_N", "RAY", "N", 1e-3),
        ("RBy_N", "RBY", "N", 1e-3),
        ("sx_m_MPa", "SXM", "MPa", 1e-5),
        ("sx_c_MPa", "SXC", "MPa", 1e-5),
    ]
    for col_py, key_apdl, uni, tol in mapa_apdl:
        agregar("M1_APDL_vs_PY", f"apdl_vs_py_{col_py}", m1[col_py], apdl[key_apdl], tol, uni, "Consistencia APDL vs PyMAPDL en M1")

    # 3. Cambios entre M2 y M3 para UY y SX
    m2 = next(r for r in conv if r["malla"] == "M2")
    m3 = next(r for r in conv if r["malla"] == "M3")
    for var, uni, tol in [("u_c_mm", "mm", 0.05), ("sx_m_MPa", "MPa", 0.05), ("sx_c_MPa", "MPa", 0.05)]:
        agregar("M2_vs_M3", f"convergencia_{var}", m3[var], m2[var], tol, uni, "Variacion entre mallas M2 y M3")

    # 4. Escalamiento lineal con q a Ec fijo (en estudio parametrico)
    grupos_ec = {}
    for r in param:
        grupos_ec.setdefault(float(r["Ec_MPa"]), []).append(r)
    for ec, sub in grupos_ec.items():
        if len(sub) >= 2:
            sub_ord = sorted(sub, key=lambda x: float(x["q_N_mm"]))
            r_base, r_esc = sub_ord[0], sub_ord[-1]
            factor = float(r_esc["q_N_mm"]) / float(r_base["q_N_mm"])
            agregar(r_esc["caso"], "escalamiento_lineal_u_c", r_esc["u_c_mm"], float(r_base["u_c_mm"]) * factor, 1e-4, "mm", f"Linealidad con q a Ec={ec} MPa")

    # 5. Diferencia con Euler-Bernoulli (analitica)
    for r in conv:
        ref = referencia(p, float(r["q_N_mm"]), float(r["Ec_MPa"]))
        agregar(r["caso"], "eb_vs_2d_flecha", abs(float(r["u_c_mm"])), ref["flecha_mm"], 0.15, "mm", "Analitica Euler-Bernoulli vs 2D (incluye cortante)")
        agregar(r["caso"], "eb_vs_2d_sx_m", float(r["sx_m_MPa"]), ref["sx_m_MPa"], 0.10, "MPa", "Analitica Euler-Bernoulli vs 2D en madera")
        agregar(r["caso"], "eb_vs_2d_sx_c", float(r["sx_c_MPa"]), ref["sx_c_MPa"], 0.15, "MPa", "Analitica Euler-Bernoulli vs 2D en concreto")

    out_verif = SALIDAS / "verificacion.csv"
    campos = ["caso", "prueba", "valor", "referencia", "tolerancia", "unidad", "cumple", "observacion"]
    with out_verif.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    # Tabla de convergencia y figura
    out_tabla = SALIDAS / "tabla_convergencia.csv"
    with out_tabla.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["malla", "nelem", "nnodos", "u_c_mm", "sx_m_MPa", "sx_c_MPa"])
        w.writeheader()
        for r in conv:
            w.writerow({k: r[k] for k in ["malla", "nelem", "nnodos", "u_c_mm", "sx_m_MPa", "sx_c_MPa"]})

    nelems = [int(r["nelem"]) for r in conv]
    uc_vals = [abs(float(r["u_c_mm"])) for r in conv]
    ref_eb = referencia(p, p["q_N_mm"], p["Ec_MPa"])["flecha_mm"]

    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.plot(nelems, uc_vals, marker="o", label="PyMAPDL 2D (PLANE182)")
    ax.axhline(ref_eb, linestyle="--", color="tab:red", label="Analitica Euler-Bernoulli")
    ax.set_xlabel("Numero de elementos")
    ax.set_ylabel("|u_c| en (2500, 0) [mm]")
    ax.set_title("Convergencia de malla: flecha maxima")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(SALIDAS / "convergencia_flecha.png", dpi=200)
    plt.close(fig)
    print("Generados:", out_verif, out_tabla, SALIDAS / "convergencia_flecha.png")


if __name__ == "__main__":
    generar_verificacion()