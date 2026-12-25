FILE:desk/tasks/task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse.md
---
sldb:
  by: agent
  at: '2026-12-18T09:31:47Z'
  authority: generated
  via: save_document_payload
id: task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- 8d433b65
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
depends_on: []
pills: []
files:
- src/specir/models/domain.py
- src/specir/extract/plan.py
- src/specir/extract/write.py
- src/specir/impact.py
- tests/extract/test_essential_fields.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2b cada nodo extraido nombra sus anclas en su propio campo y description deja de guardarse

## Rationale

_Explain why this task exists or the business driver behind it._

M2a (specIR 8d433b65) dejó de guardar el detalle de lo extraído, salvo description. description se quedó porque es el único vínculo del nodo con su ancla: el extractor escribe ahí `path:line símbolo [anchor-…]`, y specir impact (impact.py:_anchor_names_of y nodes_for_files), write.py:_flag_moved_legacy y las pruebas de anclas lo leen de ese texto. Leer un vínculo dentro de una prosa es frágil, y la tabla de m2-lo-esencial.md dice que el ancla reemplaza a eso.

## Goal

_Describe the concrete result this task must produce._

SpecIRNodeDoc tiene un campo anchors (lista de nombres de CodeAnchorDoc), y el extractor lo llena con las anclas de los hechos que el nodo representa. impact, _flag_moved_legacy y las pruebas leen las anclas de ese campo. description deja de escribirse en lo extraído, y specir impact da los mismos nodos que antes sobre el blog.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/models/domain.py (el campo), src/specir/extract/plan.py (llenarlo y quitar description de ESENCIAL), src/specir/extract/write.py, src/specir/impact.py y sus pruebas en tests/extract y tests/test_impact_reaches_work_documents.py. Fuera: los readers de kimun-plugin-specir, sacar lo extraído de git (M2c) y los nodos declarados por personas, cuya description sigue siendo suya.

## Implementation Path

_Outline the expected implementation route or affected surface._


1. models/domain.py: agregar a SpecIRNodeDoc el campo anchors: list[str] = Field(default_factory=list, description=...). Cada elemento es el nombre de un CodeAnchorDoc. Va vacío en un nodo declarado.
2. extract/plan.py: Planned guarda en anchors las anclas de sus hechos, con anchor_refs(facts) y anchor_name, las mismas que hoy se escriben entre corchetes en description. anchors entra en ESENCIAL para todas las clases, y description sale de ESENCIAL (el comentario de M2a que la retenía se borra). symbol se queda.
3. impact.py: _anchor_names_of lee payload["anchors"]. Mientras convivan stores viejos, si anchors está vacío vuelve a leer description; un comentario dice que ese respaldo se va con M2c. nodes_for_files hace lo mismo con su búsqueda por path:line.
4. write.py:_flag_moved_legacy: igual, primero anchors y después description como respaldo.
5. Pruebas: test_every_node_and_edge_names_anchors_with_file_line_and_source_hash (blog) y su par de test_frontend_extraction.py leen los nodos por anchors y las relaciones por notes, como antes. Las expectativas que M2a devolvió sobre description (test_blog_extraction, test_fastapi_extraction, test_extract_python_cli) pasan a comprobar el ancla en anchors. test_essential_fields.py vuelve a poner description entre los campos quitados y comprueba que todo nodo extraído trae anchors no vacío.
6. tests/test_impact_reaches_work_documents.py pasa sin cambiar sus nodos esperados. Si alguna expectativa dependía de description, detenerse y reportarlo.
Aclaraciones:
- test_impact_reaches_work_documents.py solo se ejecuta y no se edita. Su resultado actual en main es la línea base.
- Cada elemento de anchors es el nombre completo del CodeAnchorDoc, sin corchetes (anchor-<16 hex>), igual que lo que hoy va entre corchetes.
- Clases: todas las de ESENCIAL, que son solo las extraídas. Los nodos declarados no pasan por Planned.
- Un nodo extraído sin hechos anclados (como el ApiOperationDoc de una tabla de rutas declarada) queda con anchors vacío. test_essential_fields lo exime solo si su Planned no tiene hechos.
- Las relaciones no cambian: sus anclas siguen en attributes.anchors y en notes, como hoy.
- Respaldo: por nodo, si anchors está vacío se lee description. Un nodo legítimamente sin anclas tampoco tiene anclas en su description, así que el respaldo no encuentra nada y es correcto. Se retira en M2c, cuando lo extraído se regenere entero.
- La suite completa se corre una vez al final; no debe tener fallos que main no tenga.
- __template__: si las clases declaran __template__ con los campos, se agrega anchors con el marcador de campo opcional que ya usa description.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_extract_python_cli.py tests/test_dependency_invariants.py tests/test_impact_reaches_work_documents.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación con test_essential_fields.py comprobando que ningún nodo extraído trae description y que todos traen anchors. La suite completa de specIR no tiene fallos nuevos respecto de main.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
