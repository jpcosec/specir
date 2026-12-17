REFORMULACION
- Propósito: que una tarea de código de specIR pueda cerrarse usando como evidencia una suite de tests de un repo hermano (kimun-plugin-specir), mediante un puente de test en specIR.
- Resultado: nuevo archivo tests/test_kimun_plugin_suite.py que ejecuta `python -m pytest -q tests/test_plugin.py` en ../../kimun-plugins/kimun-plugin-specir mediante `deskops.testing.foreign_suites.run_foreign_suite`, con env = os.environ + KIMUN_BIN (del ambiente o ../../kimun/bin/kimun desde la raíz). Si falta la carpeta del plugin o el binario KIMUN_BIN, se salta nombrando la ruta; si el binario existe y la suite falla, el test falla.
- Repo: specIR (este repo). Archivos: tests/test_kimun_plugin_suite.py (nuevo). Sin cambios en la suite del plugin ni en deskops.
- Límites: no editar otros repos; no mocks ni datos fabricados; validación con PYTHONHASHSEED=0; cierre con evidencia: el test, el commit, runs/repro/mc-m0b.log y un MaterializationContractDoc hacia el archivo.

AMBIGUEDADES
1. "Un test de specIR corre la suite de kimun-plugin-specir y falla si ella falla." No indica si la suite debe ejecutarse con timeout o si un fallo de infraestructura (p. ej., error al lanzar el subproceso) cuenta como fallo o como skip. Obligaría a inventar la política de errores.
2. "resuelto desde la raíz de specIR" (Implementation Path). No precisa si la raíz se obtiene por `__file__`, por cwd o por un marcador; inventarlo afecta a la resolución de rutas.
3. "env es os.environ más KIMUN_BIN: el del ambiente o, si no está" — no define si una variable KIMUN_BIN presente pero vacía o apuntando a una ruta inexistente se trata como "no está". Obligaría a inventar el criterio de precedencia.
4. "Si no existe la carpeta del plugin o el archivo de KIMUN_BIN, pytest.skip" — no define qué pasa si existe KIMUN_BIN pero no es ejecutable. Obligaría a inventar.
5. "deskops.testing.foreign_suites.run_foreign_suite(command, cwd=..., env=...)" — la firma de retorno y el criterio de "falla" (código de salida, parseo de salida) no se especifican.
6. "comprobado a mano, revertido" (Done When) — no dice qué cambio exacto revertir ni cómo registrar la reversión en runs/repro/mc-m0b.log. Obligaría a inventar el procedimiento.
7. "Evidencia de cierre: ... un MaterializationContractDoc" — el input no define su contenido ni cómo se crea; obligaría a inventar el formato.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas: TaskDoc; README del plan modelo-coherente; tests/test_imports.py (para confirmar que solo revisa src/specir); pills ligadas (patrón kimun-plugin, guardrails de pruebas, frontera de otros repos, anti-mock); la ruta ../../kimun-plugins/kimun-plugin-specir (existencia de tests/test_plugin.py); deskops.testing.foreign_suites.
- Cambios previstos: crear tests/test_kimun_plugin_suite.py con un test que resuelve rutas desde la raíz, hace skip con ruta faltante, construye env con KIMUN_BIN y llama a run_foreign_suite; comprobar falla al romper un test del plugin (cambio temporal revertido) y guardar salida en runs/repro/mc-m0b.log.
- Dependencias: deskops importable desde el entorno de specIR; repo hermano presente en el ambiente local (no en CI).
- Validaciones futuras: `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py` y `PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py`; más la comprobación manual de fallo/skip y el commit con MaterializationContractDoc.

FUTURO
- Un humano debe decidir si el plugin y kimun estarán disponibles en CI (la tarea asume que no).
- Otro nodo (o el desk de deskops) debe confirmar la firma y contrato de run_foreign_suite si no existe aún.
- Un humano debe aprobar el cambio manual de prueba de fallo y la creación del MaterializationContractDoc.
- La ejecución de la tarea y la creación de la evidencia corresponden a un ejecutor futuro.
