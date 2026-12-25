**REFORMULACION**
- **Propósito:** que kimun lea propiedades, dueño de cada estado y contratos de aceptación de un store sldb, esté el documento donde esté.
- **Resultado:** un test en el que el estado de `desk/spec` queda unido a su entidad con `state-of` y trae su origen, y una materialización sin citar no tiene tipo. Evidencia: commit `kimun-plugin-specir:<sha>`.
- **Repo:** kimun-plugin-specir (`../../kimun-plugins/kimun-plugin-specir`), editado directamente. Toca `packages/specir/readers`, `packages/specir/onto` y `tests/test_plugin.py`.
- **Límites:** quedan fuera los demás hallazgos de primer-uso-real.md (M4) y el cambio de modelos Python.

**AMBIGUEDADES**
1. «Una relación fuera de specir/ se lee solo si su attributes trae origen»: no se define el nombre ni el formato de la clave «origen». Obligaría a inventarla.
2. «con field_type es (s/has-attribute ENTIDAD elemento)»: `ENTIDAD` no tiene valor ni fuente. Obligaría a inventar cómo se obtiene.
3. «tests/test_plugin.py» (Scope) frente a «tests/test_kimun_plugin_suite.py» (Files) y «El test nuevo»: no está claro en qué archivo va el test. Obligaría a elegir.
4. «Cambiar los modelos de Python» (fuera) frente a «Quitar MaterializationContractDoc de model-classes»: no se indica si `model-classes` es Python o Clojure. Obligaría a decidir si cae fuera de alcance.
5. «el commit citado como kimun-plugin-specir:<sha>»: el sha es un marcador sin valor. Obligaría a inventar el commit.
6. «PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py»: no indica directorio, a diferencia de los dos comandos anteriores. Obligaría a suponer la raíz.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** `packages/specir/readers/src/specir/readers.clj`, `packages/specir/onto/`, `tests/test_plugin.py`, `runs/repro/mc-m0e.log`, `desk/spec/`, `.sldb/store.yaml`.
- **Cambios previstos:** (1) patrón `**/*.md`; (2) relación `state-of` en onto; (3) en `read-node!`, distinguir por `field_type`; (4) quitar `MaterializationContractDoc` de `model-classes` y declarar `AcceptanceContract` en `accepted_by`; (5) `refresh_manifests.py`; (6) test con `_store_workspace`, inscrito en `store.yaml`.
- **Dependencias:** binario kimun en `/home/jp/proyectos/kimun/bin/kimun`, función `element`, helper `_store_workspace`, `scripts/refresh_manifests.py`.
- **Validaciones futuras:** los tres comandos de la sección Validation.

**FUTURO**
- Un ejecutor produce el commit y su sha.
- Un humano decide si el test cierra la tarea y si los hallazgos M4 se planifican aparte.
