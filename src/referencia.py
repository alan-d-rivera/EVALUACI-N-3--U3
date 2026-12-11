"""Referencia Euler-Bernoulli, independiente del solver; unidades N-mm-MPa."""


def seccion(p, Ec):
    """Devuelva ybar_mm y D_N_mm2 usando ambas capas de ancho b."""
    b = float(p["b_mm"])
    hm = float(p["hm_mm"])
    hc = float(p["hc_mm"])
    Em = float(p["Em_MPa"])
    Ec = float(Ec)

    ym = 0.5 * hm
    yc = hm + 0.5 * hc
    Am = b * hm
    Ac = b * hc

    ybar_mm = (Em * Am * ym + Ec * Ac * yc) / (Em * Am + Ec * Ac)

    Im = (b * hm**3) / 12.0 + Am * (ym - ybar_mm) ** 2
    Ic = (b * hc**3) / 12.0 + Ac * (yc - ybar_mm) ** 2
    D_N_mm2 = Em * Im + Ec * Ic

    return float(ybar_mm), float(D_N_mm2)


def referencia(p, q, Ec):
    """Devuelva flecha_mm (magnitud), RAy_N, RBy_N, sx_m_MPa y sx_c_MPa.
    Las tensiones corresponden a x=L/2; y=hm/2 y y=hm+hc/2.
    No use esta funcion para sustituir salidas del solver.
    """
    L = float(p["L_mm"])
    hm = float(p["hm_mm"])
    hc = float(p["hc_mm"])
    Em = float(p["Em_MPa"])
    Ec = float(Ec)
    q = float(q)

    ybar_mm, D_N_mm2 = seccion(p, Ec)

    flecha_mm = (5.0 * q * (L**4)) / (384.0 * D_N_mm2)
    RAy_N = 0.5 * q * L
    RBy_N = 0.5 * q * L

    M_mid = (q * (L**2)) / 8.0
    ym = 0.5 * hm
    yc = hm + 0.5 * hc
    sx_m_MPa = -Em * M_mid * (ym - ybar_mm) / D_N_mm2
    sx_c_MPa = -Ec * M_mid * (yc - ybar_mm) / D_N_mm2

    return {
        "flecha_mm": float(flecha_mm),
        "RAy_N": float(RAy_N),
        "RBy_N": float(RBy_N),
        "sx_m_MPa": float(sx_m_MPa),
        "sx_c_MPa": float(sx_c_MPa),
    }
