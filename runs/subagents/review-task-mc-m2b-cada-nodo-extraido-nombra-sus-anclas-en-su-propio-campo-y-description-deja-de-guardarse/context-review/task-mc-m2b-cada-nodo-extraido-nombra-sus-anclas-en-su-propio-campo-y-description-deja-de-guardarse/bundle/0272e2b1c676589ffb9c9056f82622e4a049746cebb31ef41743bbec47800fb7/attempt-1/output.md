## REFORMULACION

- **Propósito:** que cada nodo extraído de specIR guarde sus anclas en un campo propio, `anchors`, y deje de guardar `description`. Así impact, write y las pruebas leen el vínculo con el código sin parsear prosa.
- **Resultado:** `SpecIRNodeDoc.anchors` (nombres `anchor-<16hex>`) llenado en `Planned.payload()`. `description` sale de ESENCIAL. Los lectores usan `anchors` y, para stores viejos, `description` como respaldo. `specir impact` devuelve los mismos nodos sobre el blog.
- **Repo:** `specir`.
- **Límites:** no toca los readers de kimun-plugin-specir, ni M2c (sacar lo extraído de git), ni los nodos declarados por personas.

## AMBIGUEDADES

1. "Planned guarda en anchors las anclas de sus hechos, con anchor_refs(facts) y anchor_name": `anchor_refs` devuelve refs `code:<path>::<name>`, no nombres `anchor-<16hex>`. Hay que inventar la conversión `anchor_name(ref)` y decidir si `anchors` de RelationDoc, que hoy guarda refs, cambia de forma.
2. "Los nodos declarados no pasan por Planned": `Planned.payload()` tiene un assert para `declarado` de `ApiOperationDoc` escrito por `extract_routes`. Hay que decidir si ese nodo recibe `anchors` vacío o queda fuera.
3. "Done When: todos traen anchors" frente a "test_essential_fields lo exime si su Planned no tiene hechos": no está claro qué aserción aplicar.
4. "_flag_moved_legacy: igual": para RelationDoc las anclas están en `attributes.anchors`, y el código lee `attributes or payload`. No se dice de dónde debe leer el respaldo.
5. "el marcador de campo opcional que ya usa description": en `_template`, description usa `⸢rev,markdown•description⸥`, que no es opcional. Falta el marcador para una lista.
6. Los tests nombrados (test_blog_extraction, test_frontend_extraction, test_fastapi_extraction, test_extract_python_cli, test_every_node_and_edge…) y test_impact_reaches_work_documents.py no están en el input. No puedo saber qué expectativas dependen de `description`, ni cuál es la línea base "en main".

## DRY-RUN

Hipotético, sin ejecutar nada.

- **Lecturas:** `domain.py` (SpecIRNodeDoc, _template), `plan.py` (Planned.payload, ESENCIAL, anchor_refs, anchor_name), `write.py` (_flag_moved_legacy, ANCHOR_NAME), `impact.py` (_anchor_names_of, nodes_for_files), `test_essential_fields.py`. Los demás tests no se han provisto.
- **Cambios previstos:** añadir `anchors` a SpecIRNodeDoc. Llenarlo en Planned.payload con `anchor_name` de cada ref. Quitar `description` de ESENCIAL, redefiniendo `_TITLE` porque todas las clases lo comparten. Añadir el respaldo en los tres lectores. Actualizar las pruebas listadas.
- **Dependencias:** 8d433b65 (M2a, que retiene description), m2-lo-esencial.md, task-mc-m2-extraccion-liviana, y la API de sldb (`indexed_payloads`, `anchors_resolve`).
- **Validaciones futuras:** el comando de Validation (pytest sobre tests/extract, test_extract_python_cli, test_dependency_invariants y test_impact_reaches_work_documents). Después, la suite completa comparada con main.

## FUTURO

- Un humano decide si el respaldo a `description` se mantiene hasta M2c.
- M2c regenera lo extraído entero y retira el respaldo.
- Un ejecutor obtiene la línea base de test_impact_reaches_work_documents.py en main.
