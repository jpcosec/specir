**REFORMULACIÓN**
- **Propósito:** que specIR siga funcionando cuando sldb escriba solo la dirección canónica `st/Modelo/nombre` (AD09), sin producir nunca la forma vieja `Modelo:nombre`.
- **Resultado:** ninguna dirección armada a mano en `src`; pasan los tests de extract, ux, install y mcp; `element` en kimun-plugin-specir acepta ambas formas y devuelve el mismo nombre.
- **Repo:** specir (principal) y kimun-plugin-specir (secundario).
- **Límites:** no cambia sldb; no reescribe RelationDocs ya guardados; no mueve documentos de otros repos; deja fuera las otras tres escrituras viejas.

**AMBIGÜEDADES**
1. "sldb 0.1.17 o posterior del checkout ../sldb": no dice qué versión tiene ese checkout. Obligaría a asumir que la cumple.
2. "Leer sus docstrings antes de usarlas": no fija el comportamiento de `format_address`, `parse_address` ni `normalize_address`. Obligaría a inferirlo.
3. "los tests que comparan esas direcciones": Validation solo lista cuatro rutas de tests. No define si el resto de `tests/` (271 coincidencias) entra.
4. "Un argumento que escribe una persona … se sigue aceptando en la forma que acepte sldb": no dice si el filtro `view` de ux/dictionary.py cambia o queda igual.
5. "element debe dar el mismo término, nombre": no define cómo tratar los sufijos `/campo`, `#seccion` y `@campo`.
6. "las otras tres escrituras viejas": no las enumera.
7. "../../kimun-plugins/kimun-plugin-specir": no indica desde qué directorio se resuelve la ruta relativa.
8. "robocop2, el comando integrate.suite" y "materialización hacia src/specir/impact.py": no dice cómo se ejecuta robocop2 ni qué significa materializar.

**DRY-RUN** (hipotético, sin ejecutar nada)
- **Lecturas:** el TaskDoc; los docstrings de `sldb.api`; los módulos de src/specir listados; `readers.clj` y `tests/test_plugin.py` del plugin.
- **Cambios previstos:** guardar la línea base de tests en `runs/repro/ad08-antes.log`; reemplazar `f"{modelo}:{nombre}"` y las comparaciones por prefijo con funciones de `sldb.api`, salvo `modulo:Clase` en install.py; actualizar datos y tests; en `readers.clj`, normalizar ambas formas en `element`; añadir a `test_plugin.py` un caso canónico equivalente y regenerar manifiestos.
- **Dependencias:** sldb ≥ 0.1.17 disponible; deskops be37e55ca coordinado; acceso a robocop2.
- **Validaciones futuras:** `PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py`; `integrate.suite` en robocop2; la búsqueda por regex `[A-Z][A-Za-z]+Doc:[a-z{]` en `src` sin hallazgos; commit y evidencia de materialización.

**FUTURO**
- Un comando de sldb reescribirá `source_id` y `target_id` de los RelationDocs ya guardados.
- Un humano decidirá cuándo sldb integra AD09, una vez cerradas las migraciones de sus consumidores.
- La tarea de deskops (be37e55ca) debe cerrarse junto con esta, y deskops avisará a sldb.
