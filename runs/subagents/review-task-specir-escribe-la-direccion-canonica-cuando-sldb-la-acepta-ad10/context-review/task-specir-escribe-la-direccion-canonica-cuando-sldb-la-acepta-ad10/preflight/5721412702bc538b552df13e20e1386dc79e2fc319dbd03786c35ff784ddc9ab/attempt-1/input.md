FILE:desk/tasks/task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10.md
---
sldb:
  by: agent
  at: '2026-12-18T03:05:32Z'
  authority: generated
  via: save_document_payload
id: task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-specir-usa-la-direccion-canonica-de-sldb
- e447cd7b
- 7cef6bd8
depends_on: []
pills: []
files:
- src/specir/extract/dependencies.py
- src/specir/extract/django_drf.py
- src/specir/extract/openapi.py
- src/specir/extract/plan.py
- src/specir/extract/routes.py
- src/specir/extract/write.py
- src/specir/extract/control_check.py
- src/specir/install.py
- src/specir/ux/graph.py
- src/specir/ux/dictionary.py
- src/specir/ux/matrix.py
- src/specir/impact.py
- src/specir/mcp_extension.py
- src/specir/data/views.yaml
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specIR escribe la dirección canónica cuando sldb la acepta (AD10)

## Rationale

_Explain why this task exists or the business driver behind it._

task-specir-usa-la-direccion-canonica-de-sldb (e447cd7b) dejó a specIR leyendo las dos formas, pero escribiendo Modelo:nombre: sldb rechazaba st/Modelo/nombre en DOC_REF_PATTERN y en la búsqueda de vistas y specs. sldb lo resuelve en AD10, rama ad10-canonical-doc-refs (nota 20261218-000008).

## Goal

_Describe the concrete result this task must produce._

Todo lo que specIR escribe en un store o compara con una salida de sldb usa la dirección canónica, armada con sldb.api.doc_node_id(f"{modelo}:{nombre}").

## Scope

_State what is in scope and what is out of scope._

Los archivos de files, que es la lista completa, y los tests de tests/extract, tests/ux, tests/test_install.py, tests/test_mcp_extension.py, tests/visual y tests/models que esperan Modelo:nombre en lo que specIR escribe. Si la suite completa muestra otro test así, entra también. Fuera: kimun-plugin-specir, que ya lee las dos formas (b49c971).

## Implementation Path

_Outline the expected implementation route or affected surface._

Precondición: AD10 en sldb main, comprobado con `git -C /home/jp/wt/sldb-main log origin/main --oneline | grep -i AD10`. Si AD10 sigue solo en su rama, la tarea no empieza y queda en draft.
Por "store" se entiende un store de sldb: lo que specIR escribe con sldb.api o el MCP, y los ids que compara con lo que sldb devuelve.
Lugares de escritura que 7cef6bd8 devolvió a Modelo:nombre, uno por línea:
- extract/dependencies.py, extract/django_drf.py, extract/openapi.py (incluido el id de los updates), extract/plan.py, extract/routes.py, extract/write.py y extract/control_check.py: los source_id, target_id y refs que escriben.
- install.py: los documentos que siembra.
- ux/graph.py: canonical() pasa a devolver la forma canónica.
- ux/dictionary.py y ux/matrix.py: los ids que escriben.
- impact.py y mcp_extension.py: export_id de las filas y subject de los hallazgos, solo si sldb ya los devuelve canónicos.
- data/views.yaml: el campo notation (NotationDoc:orca, NotationDoc:ifml) pasa a st/NotationDoc/orca y st/NotationDoc/ifml.
1. Cambiar cada escritura a doc_node_id(f"{modelo}:{nombre}").
2. Correr las dos carpetas de Validation. Si un test falla porque espera Modelo:nombre en algo que specIR escribe, se cambia la expectativa. Si falla en algo que devuelve sldb (hallazgos de reglas, export ids, búsquedas), primero mirar con sldb qué devuelve hoy: se cambia solo si ya es canónico; si no, esa escritura vuelve a Modelo:nombre y se anota en el informe de cierre.
3. Las lecturas siguen por normalize_address.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py tests/visual tests/models
- una vez al final: PYTHONHASHSEED=0 PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome python -m pytest -q -n 8 tests

## Done When

_Name the observable condition that makes the task complete._

Las dos validaciones pasan con sldb main con AD10. En src, git grep -nE 'f"[A-Z][A-Za-z]+Doc:\{|f"\{[a-z_]+\}:\{[a-z_]+\}"' solo encuentra lecturas o llamadas a doc_node_id, ninguna dirección de escritura armada a mano. Toda escritura que siga en Modelo:nombre queda listada en el informe de cierre, con la salida de sldb que lo justifica.

FILE:instruccion
Revisión en frío preflight de la tarea task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
