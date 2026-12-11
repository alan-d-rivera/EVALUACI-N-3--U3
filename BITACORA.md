# Bitácora

| Fecha | Predicción / decisión | Cambio | Prueba y evidencia | Commit |
|---|---|---|---|---|
| 2026-12-11 | Configurar PyMAPDL con Ansys y verificar conexión local antes de simular. | Definición de `MAPDL_EXECUTABLE` y ejecución de `src/verificar_instalacion.py`. | Registro en `salidas/instalacion_20261211_040619`. | `[HASH_COMMIT]` |
| 2026-12-11 | Esperar coincidencia entre APDL y PyMAPDL en el caso base `M1` y convergencia al refinar malla (`M1` a `M3`). | Ejecución de `src/ejecutar_apdl_base.py` y `src/estudio.py --fase convergencia`. | Registros en `salidas/apdl_20261211_040739_878663` y `salidas/convergencia_20261211_040808_259051`. | `[HASH_COMMIT]` |
| 2026-12-11 | Seleccionar malla `M2` (1280 elementos) por baja variación frente a `M3` (<0.40% en flecha, <0.03% en tensiones) y verificar linealidad en `P31`–`P33`. | Ejecución de `src/estudio.py --fase parametrico --malla M2` y `src/postproceso.py`. | Generados `salidas/verificacion.csv`, `salidas/tabla_convergencia.csv` y `salidas/convergencia_flecha.png` con pruebas en `SI`. | `[HASH_COMMIT]` |
| 2026-12-11 | Preparar informe (`informe/main.tex`, máx. 3 páginas), microdefensa (`defensa/main.tex`, máx. 1 página) y metadatos de entrega. | Redacción de `informe/main.tex`, `defensa/main.tex`, `USO_IA.md`, `entrega.json` y revisión con `verificar_entrega.py`. | Compilación LaTeX/BibTeX, revisión de límites de extensión/palabras y verificación estructural de entrega. | `[HASH_COMMIT]` |
