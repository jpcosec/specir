REFORMULACION
- Propósito: que la suite `pytest -n 4` arranque en robocop2, haciendo que `pytest --collect-only` produzca los mismos nombres de test independientemente de `PYTHONHASHSEED`.
- Resultado: en `tests/visual/test_json_payload.py`, el parámetro `ids` de `test_json_payload_keys_per_diagram_type` deja de imprimir tuplas con conjuntos desordenados; el id usa solo el nombre del archivo de la tupla. Se pide no cambiar `CASES` ni el cuerpo del test.
- Repo: `/home/jp/proyectos/SLDB_1/specir` (git).
- Límites: solo `tests/visual/test_json_payload.py`. Fuera: lo que comprueba el test, `src/`, `desk/config.json`. Hay que dar por válida la reproducción existente en `runs/repro/mc-m0c.log`.

AMBIGUEDADES
1. "Cambiar ese ids por lambda value: value[0].name if isinstance(value, tuple) else value.__name__" — el input no indica si `value[0]` es siempre un `Path` (con `.name`) o un string; si es string, `.name` fallaría. Obligaría a inventar el tipo de `value[0]`.
2. "Es el único test con ese problema: se comparó la lista completa con PYTHONHASHSEED 1 y 2" — la comparación se hizo con dos semillas; no prueba que otros parámetros no sean no deterministas con otras semillas. Obligaría a asumir que dos semillas bastan.
3. "Done When: diff no imprime nada y el archivo de test pasa" — no define si "pasa" exige también la suite completa con `-n 4` en robocop2, que es el motivo declarado en Rationale. Obligaría a inventar el criterio de cierre.
4. "La reproducción ya está en runs/repro/mc-m0c.log" — el input no dice si ese log está versionado o accesible para el ejecutor. Obligaría a suponer su existencia.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas: `tests/visual/test_json_payload.py` (decorador `parametrize` de `test_json_payload_keys_per_diagram_type`, definición de `CASES`); `runs/repro/mc-m0c.log` como referencia.
- Cambios previstos: una sola línea, el argumento `ids=` del decorador, sustituido por `lambda value: value[0].name if isinstance(value, tuple) else getattr(value, "__name__", str(value))` (o equivalente, según la ambigüedad 1).
- Dependencias: Python con pytest y pytest-xdist; `CASES` debe ser un iterable de tuplas `(ruta, conjunto)` o clases.
- Validaciones futuras: (a) los dos `--collect-only` con `PYTHONHASHSEED=1` y `=2`, y `diff` vacío; (b) `pytest -q tests/visual/test_json_payload.py` en verde. Según el Rationale, debería añadirse (c) la suite con `-n 4` en robocop2.

FUTURO
- Un humano debe decidir si la validación en robocop2 (`-n 4`) forma parte del cierre.
- Un nodo ejecutor produce el cambio de una línea y corre las validaciones.
- Un humano decide si el log `runs/repro/mc-m0c.log` se conserva como evidencia.
