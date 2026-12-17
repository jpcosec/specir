### Reformulación del Encargo

- Crear `tests/test_kimun_plugin_suite.py` en `specir`.
- El test debe orquestar la suite de `kimun-plugin-specir` usando `deskops.testing.foreign_suites.run_foreign_suite`.
- La ejecución debe correr `python -m pytest -q tests/test_plugin.py` con `cwd` apuntando a `../../kimun-plugins/kimun-plugin-specir` desde la raíz de `specir`.
- El test debe heredar el estado de la suite remota: falla si un test del plugin falla; salta si faltan rutas/env vars; pasa si la suite sana.
- El cierre requiere el archivo, un commit, y un `MaterializationContractDoc` hacia el nuevo test.

### Ambigüedades e Identificados

- **`KIMUN_BIN` por defecto**: La instrucción dice "si no está [en ambiente], `../../kimun/bin/kimun` desde la raíz". Ambigüedad: `../../kimun` sugiere una estructura de directorios específica que podría no existir en todas las implementaciones o ser relativo al ejecutor vs al archivo.
- **`env` exacta**: Dice `os.environ más KIMUN_BIN`. Ambigüedad: ¿Se debe purgar alguna var de entorno peligrosa para la ejecución aislada?
- **Manejo de `skip`**: La instrucción dice "pytest.skip con la ruta que falta". Ambigüedad: ¿Debe el test fallar explícitamente con un mensaje de skip si la ruta es relativa y no resuelve, o confiar en el catch de `run_foreign_suite`?
- **Evidencia de "hecho a mano"**: El campo "Done When" menciona "comprobado a mano, revertido, y la salida guardada". Ambigüedad: ¿El ejecutor debe ejecutar este paso de verificación manual o solo entregar el código que lo permite?

### Dry-Run (Sin Ejecución)

- **Archivos afectados**:
    - Nuevo: `tests/test_kimun_plugin_suite.py`.
- **Dependencias externas**:
    - `deskops.testing.foreign_suites` (importación permitida según `test_imports.py`).
    - `kimun-plugin-specir/tests/test_plugin.py` (ruta relativa).
    - `kimun` binario (ruta relativa o env var).
- **Lógica esperada**:
    1. Importar `run_foreign_suite` de `deskops.testing.foreign_suites`.
    2. Determinar `cwd` relativo: `Path(__file__).parent / '../../kimun-plugins/kimun-plugin-specir'`.
    3. Verificar existencia de `cwd` y archivo `tests/test_plugin.py`. Si falta: `pytest.skip(f"Ruta no encontrada: ...")`.
    4. Determinar `KIMUN_BIN`: `os.environ.get('KIMUN_BIN', str(Path.cwd() / '../../kimun/bin/kimun'))`.
    5. Verificar existencia de `KIMUN_BIN`. Si falta: `pytest.skip(f"Binario no encontrado: ...")`.
    6. Configurar `env` copiando `os.environ` y añadiendo `KIMUN_BIN`.
    7. Llamar `run_foreign_suite('python -m pytest -q tests/test_plugin.py', cwd=cwd, env=env)`.
    8. Asegurar que la salida de `run_foreign_suite` se mapee correctamente al estado del test (fail/skip/pass).
- **Bloqueos potenciales**:
    - Falta de `deskops` en `PYTHONPATH` si no está instalado.
    - Estructura de directorios `kimun-plugins/` ausente.
