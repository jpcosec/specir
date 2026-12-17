## REFORMULACION
- **Propósito:** que una tarea de código de specIR pueda cerrarse con evidencia, mediante un puente que ejecuta la suite de kimun-plugin-specir desde pytest.
- **Resultado:** un archivo nuevo, `tests/test_kimun_plugin_suite.py`, con un test que llama a `run_foreign_suite` sobre `tests/test_plugin.py` del plugin. Falla si la suite falla y se salta nombrando la ruta si falta kimun o el plugin.
- **Repo:** specir. El plugin no debe cambiar.
- **Límites:** solo ese archivo nuevo. No se toca la suite del plugin ni deskops. La evidencia de los casos malos va a `runs/repro/mc-m0b.log`. El cierre exige commit y un MaterializationContractDoc.

## AMBIGUEDADES
1. "Fuera: cambiar la suite del plugin" frente a "agrega un test con assert False a tests/test_plugin.py del plugin". Obligaría a decidir si la edición temporal del plugin está permitida aunque se revierta, lo que choca con "No editar archivos de otros repos".
2. "pytest.skip con la ruta que falta" frente a "Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo". Obligaría a decidir si saltar equivale a bloqueo o a cierre válido.
3. "Done When: El test pasa con la suite del plugin sana". No dice si un skip por `pytest.importorskip` de deskops cuenta como cumplido.
4. "La función no devuelve nada: ella misma hace fallar el test". El comportamiento y la firma de `run_foreign_suite` no aparecen en el input, así que habría que suponerlos.
5. "PYTHONHASHSEED=0 python -m pytest" frente a "Los tests de Python de specIR usan el Python de anaconda". No se indica qué intérprete usar.
6. "creado con deskops add materialization" y "el commit". No se especifica el comando completo ni en qué repo se hace el commit.
7. `runs/repro/` aparece en Done When pero no en `files`, y no se sabe si el directorio existe.

## DRY-RUN
- **Lecturas:** el TaskDoc; las pills de patrón del plugin, pruebas por nivel, frontera de otros repos y sin mocks; los rituales execution y closeout; `tests/test_imports.py`; `tests/test_plugin.py` del plugin.
- **Cambios previstos (hipotéticos):** crear `tests/test_kimun_plugin_suite.py` con `PROJECTS = parents[3]`, `PLUGIN` y `kimun` resueltos desde `KIMUN_BIN`, y la llamada a `run_foreign_suite` con lista de argumentos y `env`. Escribir `runs/repro/mc-m0b.log` con las dos salidas de caso malo. Revertir el plugin con `git checkout`.
- **Dependencias:** el repo kimun-plugin-specir, el binario `kimun` en `../kimun/bin/kimun`, el paquete deskops con `foreign_suites` y pytest.
- **Validaciones futuras:** los dos comandos de Validation con `PYTHONHASHSEED=0`, `git status` limpio en el plugin y el commit.

## FUTURO
- deskops (`add materialization`) produce el MaterializationContractDoc.
- El ejecutor produce `runs/repro/mc-m0b.log`.
- Un humano decide las ambigüedades 1, 2 y 3 (edición temporal del plugin y política de skip), elige el intérprete de la ambigüedad 5 y aprueba el cierre.
