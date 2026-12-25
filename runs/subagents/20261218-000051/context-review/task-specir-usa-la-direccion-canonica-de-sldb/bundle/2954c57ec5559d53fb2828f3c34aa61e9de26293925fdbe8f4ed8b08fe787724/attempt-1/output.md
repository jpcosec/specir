## REFORMULACION
- **Propósito:** que specIR siga funcionando cuando sldb escriba solo la dirección canónica `st/Modelo/nombre` y AD09 retire `export_id`, sin añadir nada a sldb.
- **Resultado:** ningún documento de specIR se escribe con la forma vieja `Modelo:nombre`, y los tests pasan con un sldb que trae la dirección canónica.
- **Repo:** specir (`src/specir`, datos, `specir/`, `skills/use-specir`, tests). En paralelo, kimun-plugin-specir (`element` en `readers.clj`, `tests/test_plugin.py`).
- **Límites:** no se reescriben `source_id`/`target_id` de RelationDoc ya guardados, no se tocan las otras tres escrituras viejas y no se migran documentos de otros repos.

## AMBIGUEDADES
1. "sldb 0.1.17 o posterior del checkout ../sldb, sin cambiar nada": no dice si esa versión ya emite solo dirección canónica o todavía emite `export_id`. Obligaría a inventar qué comportamiento prueba la validación.
2. "Reemplazar cada f\"{modelo}:{nombre}\"": Done When solo busca `[A-Z][A-Za-z]+Doc:[a-z{]`, que no detecta construcciones dinámicas como esa. Obligaría a inventar el criterio de cierre para ellas.
3. "element debe dar el mismo término, nombre, para las dos formas": no define cómo tratar el prefijo `store:` ni los sufijos "/campo, #seccion o @campo". Obligaría a inventar la normalización.
4. "Un argumento que escribe una persona... se sigue aceptando en la forma que acepte sldb": no dice qué formas acepta sldb hoy ni si el filtro `view` acepta ambas.
5. "lo hará un comando de sldb": el paso 6 no nombra el comando. `sldb edges canonicalize [--apply]` aparece solo en references.
6. "una materialización hacia src/specir/impact.py": el término no está definido en el documento.
7. Validation: el pill de pruebas dice que una micro corre solo su test, y el campo no aclara si esta tarea es micro. Además `files` lista dos archivos, mientras el paso 3 nombra once módulos. "robocop2" y `desk/config.json` no están en el input.

## DRY-RUN
- **Lecturas (hipotéticas):** TaskDoc y sus pills; `desk/config.json`; las docstrings de `sldb.api` (`format_address`, `parse_address`, `normalize_address`, `resolve_address`); los módulos del paso 3; `readers.clj` del plugin.
- **Cambios previstos:** correr la suite sin cambios y guardar la salida en `runs/repro/ad08-antes.log`. Reemplazar las construcciones `Modelo:nombre` por funciones de sldb, salvo `_declaration_for` en `install.py`. Actualizar datos y tests. En el plugin, ajustar `element` y añadir un test canónico en `tests/test_plugin.py`, luego correr `scripts/refresh_manifests.py`.
- **Dependencias:** sldb con esas funciones confirmadas; deskops `be37e55ca`, que cierra junto con esta tarea.
- **Validaciones futuras (no ejecutadas):** `PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py`; `integrate.suite` en robocop2; el grep de cierre.

## FUTURO
- Un humano decide qué versión de sldb se fija y si AD09 entra en esta tarea o queda pendiente.
- Un humano decide si el grep de cierre se amplía para cubrir construcciones dinámicas.
- Un humano decide si se ejecuta el comando de sldb que reescribe RelationDoc (paso 6) y cuándo.
- Un humano confirma el significado de "materialización" y la lista definitiva de `files`.
- Un nodo ejecutor implementa los cambios y hace el commit.
