## REFORMULACION
- **Propósito:** que cada nodo extraído nombre sus anclas en un campo propio `anchors`, en lugar de leerlas de `description`, y que `description` deje de escribirse en lo extraído, sin que `specir impact` cambie sus nodos.
- **Resultado:** `SpecIRNodeDoc.anchors` (lista de nombres de CodeAnchorDoc), llenado por `plan.py`. `impact.py` y `write.py` leen `anchors` con respaldo a `description` mientras convivan stores viejos. Pruebas actualizadas y validadas con pytest.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** fuera los readers de kimun-plugin-specir, sacar lo extraído de git (M2c) y los nodos declarados por personas.

## AMBIGUEDADES
1. «Mientras convivan stores viejos»: no define cómo se detecta un store viejo ni cuándo termina la convivencia. Obligaría a inventar el criterio del respaldo (por store, por nodo o por versión).
2. «si anchors está vacío vuelve a leer description»: un nodo sin hechos, como un ApiOperationDoc declarado, tiene `anchors` vacío de forma legítima. No se dice si en ese caso también se lee `description`.
3. «tests/test_impact_reaches_work_documents.py pasa sin cambiar sus nodos esperados»: el archivo figura en Scope como modificable, pero aquí se exige que pase sin cambios. No queda claro si se edita o solo se verifica.
4. «specir impact da los mismos nodos que antes sobre el blog»: no hay línea base (snapshot, comando o salida previa) contra la que comparar.
5. «y las relaciones por notes, como antes»: `_flag_moved_legacy` lee `notes` en las aristas, pero `plan.py` ya guarda sus anclas en `attributes.anchors`. No se dice cuál de las dos lecturas usar.
6. «La suite completa de specIR no tiene fallos nuevos respecto de main»: Validation solo lista un subconjunto de pytest. No está dicho si la suite completa forma parte de la validación ni cómo se compara con main.
7. `__template__` de cada clase no incluye `anchors`. No se dice si hay que añadirlo ni con qué marcador (`rev,list` u `optrev,list`).

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `models/domain.py`, `extract/plan.py`, `extract/write.py`, `impact.py`, `tests/extract/test_essential_fields.py` y las pruebas de anclas nombradas.
- **Cambios previstos:**
  1. Añadir `anchors: list[str]` a `SpecIRNodeDoc`.
  2. En `plan.py`, llenar `anchors` con `anchor_refs` y `anchor_name`, añadirlo a ESENCIAL y quitar `description` de `_TITLE`.
  3. En `impact.py`, hacer que `_anchor_names_of` y `nodes_for_files` lean `anchors` con respaldo a `description`.
  4. En `write.py`, aplicar la misma lectura en `_flag_moved_legacy`.
  5. Pasar las expectativas de blog, fastapi y CLI a comprobar `anchors`.
- **Dependencias:** `task-mc-m2-extraccion-liviana` (M2a, commit 8d433b65). `depends_on` está vacío.
- **Validaciones futuras:** el comando pytest listado en Validation; la comparación de `specir impact` sobre el blog, pendiente de línea base (ambigüedad 4); y la suite completa frente a main, pendiente de confirmar (ambigüedad 6).

## FUTURO
- Retirar el respaldo a `description` y sacar lo extraído de git: lo cubre M2c, otro nodo.
- Definir la línea base de `impact` sobre el blog: lo decide una persona o un nodo previo.
- Criterio de detección de stores viejos: lo decide una persona.
- Commit y actualización del Board: corresponden al cierre (ritual closeout), no a esta revisión.
