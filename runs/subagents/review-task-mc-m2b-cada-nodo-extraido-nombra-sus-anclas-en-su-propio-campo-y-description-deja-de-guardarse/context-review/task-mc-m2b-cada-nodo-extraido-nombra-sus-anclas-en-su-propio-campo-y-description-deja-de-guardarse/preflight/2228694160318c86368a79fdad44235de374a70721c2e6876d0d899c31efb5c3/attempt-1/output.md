## REFORMULACION

- **Propósito:** que cada nodo extraído guarde sus anclas en un campo propio, `anchors`, en lugar de leerlas del texto de `description`, y que `description` deje de escribirse en lo extraído.
- **Resultado:** `SpecIRNodeDoc.anchors` (lista de nombres de `CodeAnchorDoc`) llenado en `extract/plan.py` con `anchor_refs` y `anchor_name`. `impact.py` y `write.py:_flag_moved_legacy` leen `anchors` con respaldo en `description` mientras convivan stores viejos. `specir impact` devuelve los mismos nodos sobre el blog.
- **Repo:** specIR (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** dentro, `domain.py`, `plan.py`, `write.py`, `impact.py` y sus pruebas. Fuera, los readers de kimun-plugin-specir, borrar lo extraído de git (M2c) y los nodos declarados por personas.

## AMBIGUEDADES

1. "tests/test_impact_reaches_work_documents.py pasa sin cambiar sus nodos esperados" contradice que ese archivo figure en "sus pruebas en tests/extract y tests/test_impact_reaches_work_documents.py" dentro del alcance. No se sabe si se edita o solo se ejecuta.
2. "anchor_refs(facts) y anchor_name, las mismas que hoy se escriben entre corchetes en description" no define el formato exacto del valor (¿`anchor-…` completo o sin corchetes?). Obliga a inventar la forma de `anchors`.
3. "anchors entra en ESENCIAL para todas las clases" no enumera las clases. Obliga a suponer si incluye nodos declarados.
4. "todo nodo extraído trae anchors no vacío" no dice qué pasa con un nodo extraído sin hechos anclados. Obliga a inventar si es error o excepción.
5. "todo nodo y arista… por notes" habla de aristas, pero ningún paso dice cómo se llenan sus anclas. `Edge` no aparece en la ruta de implementación.
6. "Mientras convivan stores viejos" no da criterio para retirar el respaldo a `description`. Solo remite a M2c, que está fuera de alcance.
7. La validación lista un subconjunto de pytest, pero "La suite completa de specIR no tiene fallos nuevos respecto de main" no dice si la suite completa es condición de cierre.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** `SpecIRNodeDoc` en `domain.py`; `Planned`, `ESENCIAL`, `anchor_refs` y `anchor_name` en `plan.py`; `_flag_moved_legacy` en `write.py`; `_anchor_names_of` y `nodes_for_files` en `impact.py`; pruebas de `tests/extract` y de `test_impact_reaches_work_documents.py`.
- **Cambios previstos:** añadir `anchors` a `domain.py`; que `Planned` lo llene y quite `description` de `ESENCIAL`; que `impact.py` y `write.py` lean `anchors` con respaldo a `description`; que las pruebas de blog, frontend y CLI comprueben las anclas en `anchors`; que `test_essential_fields.py` invierta su expectativa.
- **Dependencias:** M2a (8d433b65) aplicado; referencia a `task-mc-m2-extraccion-liviana`.
- **Validaciones futuras:** el comando pytest listado y una comparación de `specir impact` sobre el blog frente a `main`.

## FUTURO

- Un humano decide si `test_impact_reaches_work_documents.py` se modifica o solo se verifica (ambigüedad 1).
- Un humano o un nodo de diseño fija el formato de ancla y el esquema de anclas de aristas (ambigüedades 2 y 5).
- Un humano decide el criterio de retiro del respaldo y si la suite completa es gate de cierre (ambigüedades 6 y 7).
