**REFORMULACION**
- **Propósito:** que specIR tenga un test que ejecute la suite de kimun-plugin-specir y falle si ella falla, para cerrar tareas de código de M1 con evidencia en `tests/`.
- **Resultado:** crear `tests/test_kimun_plugin_suite.py`, que llame a `deskops.testing.foreign_suites.run_foreign_suite` con `python -m pytest -q tests/test_plugin.py`, cwd en `../../kimun-plugins/kimun-plugin-specir` y `env` = `os.environ` + `KIMUN_BIN`. Si falta la carpeta del plugin o el binario de kimun, debe hacer `pytest.skip` indicando la ruta.
- **Repo:** specIR.
- **Límites:** no cambiar la suite del plugin ni deskops; no tocar otros repos; sin mocks ni datos fabricados.

**AMBIGUEDADES**
1. "resuelto desde la raíz de specIR" frente a "cwd en ../../kimun-plugins/…": no dice si `../../` parte de la raíz o de `tests/`. Obligaría a elegir la base de la ruta relativa.
2. "si no está, ../../kimun/bin/kimun desde la raíz": no aclara si "no está" significa variable no definida o vacía. Obligaría a inventar el criterio de existencia.
3. "deskops.testing.foreign_suites.run_foreign_suite(command, cwd=..., env=...)": ni el módulo ni la firma aparecen en `references`. Obligaría a asumir que existe e está instalado.
4. "python -m pytest": no indica qué intérprete (venv de specIR o del plugin). Obligaría a asumir que pytest está disponible.
5. "comprobado a mano, revertido, y la salida guardada en runs/repro/mc-m0b.log": no dice qué se revierte ni quién, y `runs/repro` no figura en `files`. Obligaría a inventar el procedimiento.
6. "un MaterializationContractDoc": ni su formato ni su ubicación se definen. Obligaría a inventarlos.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** este TaskDoc; `tests/test_imports.py` (confirmar que solo revisa `src/specir`); existencia de `tests/test_plugin.py` en el repo hermano; `KIMUN_BIN` o `../../kimun/bin/kimun`; el módulo `deskops.testing.foreign_suites`.
- **Cambios previstos:** crear `tests/test_kimun_plugin_suite.py` con el skip por ruta ausente y la llamada a `run_foreign_suite`, fallando si el código de salida no es 0.
- **Dependencias:** deskops importable, pytest, repo del plugin en ruta hermana, binario de kimun si se quiere ejecutar el caso real.
- **Validaciones futuras:** `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`; `PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py`; rotura manual revertida con salida en `runs/repro/mc-m0b.log`; commit.

**FUTURO**
- Un humano decide si `deskops.testing.foreign_suites` debe existir o crearse, y en qué repo.
- Un humano o un nodo confirma la disposición de los repos hermanos y la ruta de kimun en CI.
- Un nodo produce el MaterializationContractDoc y el log de `runs/repro`.
- Un humano fija el criterio de "suite sana" como línea base previa al cierre.
