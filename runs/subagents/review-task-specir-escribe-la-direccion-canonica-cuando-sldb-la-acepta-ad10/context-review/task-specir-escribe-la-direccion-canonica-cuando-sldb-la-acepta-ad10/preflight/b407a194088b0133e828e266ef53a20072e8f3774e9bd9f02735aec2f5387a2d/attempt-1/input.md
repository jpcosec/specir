FILE:desk/tasks/task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10.md
---
sldb:
  by: agent
  at: '2026-12-18T03:03:11Z'
  authority: generated
  via: create_document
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
- src/specir/impact.py
- src/specir/install.py
- src/specir/visual/projections.py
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

src/specir (extract/*, install.py, impact.py, mcp_extension.py, ux/*, visual/projections.py), src/specir/data/views.yaml y los tests que esperan Modelo:nombre en lo que specIR escribe. Fuera: kimun-plugin-specir, que ya lee las dos formas (b49c971).

## Implementation Path

_Outline the expected implementation route or affected surface._

Empieza cuando AD10 esté en sldb main (git -C /home/jp/wt/sldb-main log origin/main --oneline | grep -i AD10). 1. Recorrer los lugares que 7cef6bd8 devolvió a Modelo:nombre: su mensaje de commit y el informe en runs/ensayos/addr-sonnet-informe.md los listan. Cambiar cada escritura a doc_node_id(f"{modelo}:{nombre}"). 2. Los tests cuya expectativa sea lo que specIR escribe pasan a st/Modelo/nombre. Los que comparan salidas de sldb se cambian solo si sldb ya las devuelve canónicas: correr sldb y mirar la salida. 3. Las lecturas siguen por normalize_address.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py tests/visual tests/models
- una vez al final: PYTHONHASHSEED=0 PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome python -m pytest -q -n 8 tests

## Done When

_Name the observable condition that makes the task complete._

Las dos validaciones pasan con sldb main con AD10. git grep -nE 'f"[A-Z][A-Za-z]+Doc:\{' src no encuentra direcciones de escritura armadas a mano.

FILE:instruccion
Revisión en frío preflight de la tarea task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
