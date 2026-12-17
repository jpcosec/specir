REFORMULACION
- Propósito: que una tarea de código de specIR pueda cerrarse usando como evidencia la suite de tests del plugin kimun-plugin-specir, mediante un puente de un único test.
- Resultado: crear `tests/test_kimun_plugin_suite.py` que ejecute `python -m pytest -q tests/test_plugin.py` en `../../kimun-plugins/kimun-plugin-specir` (vía `deskops.testing.foreign_suites.run_foreign_suite`, con `cwd` resuelto desde la raíz del repo). Falla si la suite falla; se salta con motivo si falta el checkout del plugin o el binario kimun.
- Repo: specir (raíz de este repo). Repo externo solo de lectura/ejecución: kimun-plugins/kimun-plugin-specir.
- Límites: un archivo nuevo. Fuera de alcance: modificar la suite del plugin y modificar deskops. Sin mocks ni datos fabricados. Si `tests/test_imports.py` rechaza `deskops` en el test, se usa `subprocess` con el mismo comando.

AMBIGUEDADES
1. Cita: "si rechaza deskops en un test, correr el mismo comando con subprocess". No indica qué hacer si el rechazo ocurre también con subprocess ni quién decide el cambio a `tests/test_imports.py` (fuera de alcance).
2. Cita: "KIMUN_BIN se toma del ambiente y, si no está, es ../../kimun/bin/kimun desde la raíz de este repo". No aclara si ese fallback debe existir como archivo ejecutable o basta con que exista la ruta; ni cómo se distingue "binario ausente" de "binario presente pero roto".
3. Cita: "Si falta el checkout del plugin o ese kimun, el test se salta diciendo cuál falta". No define el formato del mensaje de skip ni si ausencia parcial (solo kimun) debe saltar o fallar.
4. Cita: "falla si se rompe a propósito un test del plugin (se comprueba a mano y se revierte)". Es verificación manual; no indica cómo debe quedar registrada la evidencia de esa comprobación.
5. Cita: "PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py". No especifica si el propio test debe fijar `PYTHONHASHSEED` para la suite externa o solo heredarlo del ambiente.

DRY-RUN
- Lecturas previstas: `desk/drawer/plans/modelo-coherente/README.md`, `tests/test_imports.py` (reglas de importación), y la interfaz de `deskops.testing.foreign_suites.run_foreign_suite`.
- Cambios previstos: crear `tests/test_kimun_plugin_suite.py` con un único test que resuelve rutas desde la raíz del repo, comprueba la existencia del checkout del plugin y del binario kimun (`KIMUN_BIN` o fallback), invoca la suite y hace `skip` con motivo si falta algo, o falla con la salida si la suite falla.
- Dependencias: checkout de kimun-plugin-specir en `../../kimun-plugins/`; binario kimun; `deskops` importable desde tests, o alternativa por `subprocess`.
- Validaciones futuras (no ejecutadas): `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`; `PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py`; prueba manual de rotura intencional de un test del plugin con reversión posterior.

FUTURO
- Un ejecutor futuro implementa el archivo y corre las validaciones.
- Un humano decide si el skip por ausencia de plugin o kimun es aceptable para la CI de specIR, dado que la CI no tiene ninguno de los dos.
- Un humano decide si `tests/test_imports.py` debe cambiar para permitir `deskops`, si el rechazo ocurre.
