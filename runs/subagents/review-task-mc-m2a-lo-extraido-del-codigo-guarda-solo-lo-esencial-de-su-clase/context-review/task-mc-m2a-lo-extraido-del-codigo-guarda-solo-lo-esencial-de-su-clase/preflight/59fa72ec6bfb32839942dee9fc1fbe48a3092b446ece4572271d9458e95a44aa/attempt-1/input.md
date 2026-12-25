FILE:desk/tasks/task-mc-m2a-lo-extraido-del-codigo-guarda-solo-lo-esencial-de-su-clase.md
---
sldb:
  by: agent
  at: '2026-12-18T07:22:30Z'
  authority: generated
  via: save_document_payload
id: task-mc-m2a-lo-extraido-del-codigo-guarda-solo-lo-esencial-de-su-clase
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
- desk/drawer/plans/modelo-coherente/decisiones.md
depends_on: []
pills: []
files:
- src/specir/extract/plan.py
- src/specir/extract/write.py
- tests/extract/test_essential_fields.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2a lo extraido del codigo guarda solo lo esencial de su clase

## Rationale

_Explain why this task exists or the business driver behind it._

M2: lo extraído guarda identidad y ancla, y el detalle se lee del código. La tabla de lo esencial por clase está en desk/drawer/plans/modelo-coherente/m2-lo-esencial.md. JP la resolvió el 2026-12-18 (decisiones.md, "M2 con la misma regla"): queda tal cual, el título se guarda como rdfs:label y se recalcula en cada pasada, y el origen sigue PROV-O.

## Goal

_Describe the concrete result this task must produce._

Los extractores de specIR escriben de cada elemento solo lo que la tabla de m2-lo-esencial.md dice que se queda: identidad, título, origen derivado, el ancla de código, sus relaciones y los campos propios de su clase (method y route en la operación de API; test_id y accessible_name en el control cuando existen). description, framework, serializer, component, kind, event, statement y RelationDoc.sitios dejan de escribirse. specir impact da los mismos nodos que antes sobre el blog.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/extract (plan.py, write.py y los extractores que arman los campos), una tabla única de lo esencial y tests/extract. Fuera: leer el detalle por el ancla (M2b), sacar lo extraído de git (M2c), los readers del plugin y los documentos que una persona escribió (authority authored).

## Implementation Path

_Outline the expected implementation route or affected surface._


1. Una sola tabla, ESENCIAL, en src/specir/extract/plan.py (o en un módulo nuevo essential.py, importado por plan.py): por modelo de sldb, los campos de payload que se escriben. Se copia de m2-lo-esencial.md:
   - ApiOperationDoc: title, method, route.
   - InterfaceControlDoc: title, test_id y accessible_name si existen.
   - El resto de los modelos que extrae specIR (HandlerDoc, DomainOperationDoc, ApiFieldDoc, InterfaceActionDoc, PolicyDoc, PieceDoc, ScreenDoc, DomainEntityDoc, EntityAttributeDoc, TableDoc, StateDoc): title.
   - Además, todos conservan lo que ya da identidad, origen y ancla: origen, verificacion, los anchors o refs de código y lo que el modelo de sldb exige como requerido. Si el modelo pide un campo que la tabla quita, se deja con su valor vacío permitido. Si no tiene ninguno, queda en la tabla con una nota y se reporta.
2. Planned (plan.py) filtra su payload con ESENCIAL antes de escribir, en un solo lugar y no en cada extractor. Los extractores pueden seguir calculando lo que calculan: lo que no es esencial no llega al store.
3. RelationDoc: sitios deja de escribirse; el resto de la relación queda igual.
4. Lo que ya está en el store con campos viejos no se toca: write.py:_same compara solo los campos del plan, así que no cuenta como cambio. Quitar los campos viejos del store es de M2c, donde lo extraído se regenera fuera de git.
5. Tests: actualizar en tests/extract las expectativas que leían description, framework y los demás campos que se quitan, sin borrar ninguna prueba. Agregar test_essential_fields.py, que extrae el blog (el fixture que ya usa test_blog_extraction.py) y comprueba que ningún documento extraído trae un campo fuera de ESENCIAL, que ApiOperationDoc trae method y route, y que ninguna relación trae sitios.
6. Impacto: tests/test_impact*.py (o el que exista para specir impact) debe pasar sin cambiar sus expectativas de nodos. Si alguna expectativa dependía de un campo quitado, detenerse y reportarlo.
Aclaraciones:
- m2-lo-esencial.md está en el repo y se lee ahí. La lista de modelos del paso 1 es completa: todo modelo extraído que no sea ApiOperationDoc ni InterfaceControlDoc guarda title. El nombre exacto de cada modelo es el de PREFIXES en plan.py (InterfaceScreenDoc, no ScreenDoc).
- title se queda en el payload con la clave title: es el rdfs:label que lee el reader de kimun (dcterms/title hoy). Se recalcula porque cada pasada lo vuelve a escribir.
- Los requeridos se leen del modelo de sldb (model_fields con is_required()). Si un requerido no está en ESENCIAL, se agrega a ESENCIAL con un comentario en el código que diga que lo exige sldb; no hace falta otra nota.
- Los extractores no se modifican salvo que una prueba lo exija: el filtro va en Planned.
- test_id y accessible_name se escriben solo si el modelo los declara; si no, nada.
- La prueba de impacto es tests/test_impact_reaches_work_documents.py. El fixture del blog es el que importa tests/extract/test_blog_extraction.py. El mínimo de 579 no cuenta la prueba nueva.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q -n 8 tests

## Done When

_Name the observable condition that makes the task complete._

Pasa tests/extract con test_essential_fields.py nuevo, y la suite completa de specIR no baja de 579 passed. Las pruebas de impacto pasan sin cambiar los nodos esperados.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m2a-lo-extraido-del-codigo-guarda-solo-lo-esencial-de-su-clase. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
