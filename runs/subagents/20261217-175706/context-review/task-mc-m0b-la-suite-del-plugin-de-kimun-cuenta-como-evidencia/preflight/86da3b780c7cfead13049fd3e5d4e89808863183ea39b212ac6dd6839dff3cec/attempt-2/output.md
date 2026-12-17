REFORMULACION
- Propósito: que una tarea de código de specIR (M0b) pueda cerrarse usando la suite del plugin kimun-plugin-specir como evidencia, mediante un test puente en este repo.
- Resultado: un archivo nuevo, tests/test_kimun_plugin_suite.py, con un único test que ejecuta `pytest -q tests/test_plugin.py` en el plugin mediante `run_foreign_suite` y falla si ese comando no termina en 0. Si falta el plugin o el binario kimun, el test se salta indicando la ruta ausente.
- Repo: specir (este repositorio). El plugin (kimun-plugins/kimun-plugin-specir) es externo y no se modifica.
- Límites: no cambiar la suite del plugin ni deskops. Plugin sin cambios al cierre (git status limpio). Cierre con el test, un commit y un MaterializationContractDoc creado con `deskops add materialization`.

AMBIGUEDADES
1. "la carpeta que contiene SLDB_1, kimun y kimun-plugins" y `parents[3]`: el input no indica la profundidad real de tests/ respecto a la raíz de proyectos; para que el índice sea correcto habría que asumir la estructura de directorios.
2. "deskops se trae con pytest.importorskip(...)" y "run_foreign_suite": no se define qué es ni dónde está `deskops.testing.foreign_suites`; obligaría a inventar su firma y comportamiento.
3. "La función no devuelve nada: ella misma hace fallar el test": no especifica la excepción o mecanismo de fallo; el ejecutor no puede verificar el comportamiento sin asumirlo.
4. "guarda ambas salidas en runs/repro/mc-m0b.log": no indica si el log debe ser sobrescrito o anexado, ni qué formato tiene.
5. "agrega un test con assert False a tests/test_plugin.py del plugin": la ubicación exacta del test dentro del archivo no se indica; y "el plugin queda sin cambios" exige revertir con `git checkout`, pero el input no dice si el plugin tiene cambios previos no relacionados.
6. "Evidencia de cierre ... creado con deskops add materialization": el input no define los argumentos de ese comando.

DRY-RUN
Hipotético, sin ejecutar nada:
- Lecturas: el ejecutor leería este TaskDoc, la ruta de la carpeta de proyectos calculada desde `__file__`, y la existencia de `kimun-plugins/kimun-plugin-specir` y del binario kimun (o `KIMUN_BIN`).
- Cambios previstos: crear tests/test_kimun_plugin_suite.py con un test que construye la ruta del plugin, decide skip o ejecución, y llama a `run_foreign_suite` con el comando en lista. Además, para la evidencia, añadir temporalmente un `assert False` al test del plugin, ejecutar, revertir con git checkout, y repetir con `KIMUN_BIN=/no/existe`, guardando salidas en runs/repro/mc-m0b.log.
- Dependencias: pytest, deskops (importado de forma opcional), el plugin y el binario kimun.
- Validaciones futuras: `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py` y `PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py`; revisar el log de los dos casos negativos y `git status` del plugin.

FUTURO
- Un ejecutor futuro debe materializar el contrato con `deskops add materialization` y crear el commit.
- Un humano debe decidir si el plugin con cambios previos no relacionados se considera "sin cambios" para el cierre y si la ubicación del `assert False` es aceptable.
- Un nodo posterior debe definir la API real de `deskops.testing.foreign_suites` si no existe aún.
