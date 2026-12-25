## REFORMULACION

- **Propósito:** que kimun lea un spec real completo (propiedades, entidad de cada estado o atributo y contratos de aceptación) de un store sldb cuyo spec está en `specir/` o en una carpeta `spec/`, empezando por `desk/spec/` de deskops.
- **Resultado:** en kimun-plugin-specir, el lector amplía su patrón de archivos, añade la relación `of-entity`, asocia `entity` en `read-node!`, limita `AcceptanceContract` a las materializaciones citadas por `accepted_by`, regenera manifests y añade un test nuevo. Leer el repo de deskops debe tardar menos de 20 s.
- **Repo:** `../../kimun-plugins/kimun-plugin-specir`. En specIR no se modifica nada; solo se ejecuta la suite.
- **Límites:** sin cambios en `src/specir/models` ni en los demás hallazgos de `primer-uso-real.md` (M4).

## AMBIGUEDADES

1. "En specIR no se edita nada: tests/test_kimun_plugin_suite.py solo se corre", pero el TaskDoc lista ese mismo archivo en `files`. No queda claro si debe editarse. Obligaría a decidir.
2. "las dos líneas de README.md y AGENTS.md que cuentan las relaciones": el input no dice qué número escribir, así que habría que inventar el recuento final.
3. "Un documento es un nodo si su frontmatter trae la clave origen": no define si `origen` va en la raíz o dentro de `attributes`, ni si un valor vacío cuenta.
4. "element le quita el prefijo del modelo": no dice qué prefijos se quitan. En "(rdf/type b specir.onto/AcceptanceContract)", la variable `b` no está definida.
5. "python3 scripts/refresh_manifests.py" no indica en qué repo se ejecuta. La Validation usa `python` sin fijar intérprete, mientras el pill pide el de anaconda con `PYTHONHASHSEED=0`.

## DRY-RUN

- **Lecturas:** `packages/specir/readers/src/specir/readers.clj`, `packages/specir/onto/onto.clj`, `tests/test_plugin.py`, `README.md`, `AGENTS.md`, `scripts/refresh_manifests.py`, `runs/repro/mc-m0e.log` y `desk/spec/` de deskops (solo lectura).
- **Cambios previstos:** (1) patrón `{specir,**/spec}/**/*.md` en readers, con filtro por `origen` para relaciones fuera de `specir/`; (2) `relation of-entity` en onto; (3) `s/of-entity` en `read-node!` cuando hay `entity`; (4) quitar `MaterializationContractDoc` de `model-classes` y declarar `AcceptanceContract` solo para `accepted_by`; (5) regenerar manifests; (6) test nuevo con `_store_workspace` y un store real inscrito en `.sldb/store.yaml`; (7) actualizar dos líneas de README y AGENTS.
- **Dependencias:** kimun en `/home/jp/proyectos/kimun/bin/kimun` y deskops presente. Si falta, `test_kimun_plugin_suite.py` salta y no prueba nada.
- **Validaciones futuras:** los tres comandos de la sección Validation, comprobando que la suite no termine en skip.

## FUTURO

- JP decide si la edición de `tests/test_kimun_plugin_suite.py` y de README/AGENTS entra en esta tarea.
- JP fija el nombre de la clave `origen` y los prefijos que se quitan.
- El ejecutor, al cerrar, produce el commit del plugin con su sha y la `MaterializationContractDoc` de evidencia.
- Los hallazgos M4 pertenecen a otra tarea.
