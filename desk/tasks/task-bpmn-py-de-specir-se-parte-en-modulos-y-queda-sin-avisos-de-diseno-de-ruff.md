---
sldb:
  by: agent
  at: '2026-12-13T21:30:59Z'
  authority: generated
  via: create_document
id: task-bpmn-py-de-specir-se-parte-en-modulos-y-queda-sin-avisos-de-diseno-de-ruff
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# bpmn.py de specIR se parte en módulos y queda sin avisos de diseño de ruff

## Rationale

_Explain why this task exists or the business driver behind it._

radon mi da 0.00 (rango C) a src/specir/visual/renderers/bpmn.py, de 1452 líneas, y ruff con C901/PLR0911/PLR0912/PLR0915 da 32 avisos en src. lizard -C 25 ya está limpio.

## Goal

_Describe the concrete result this task must produce._

bpmn.py partido en un paquete por responsabilidad (layout, grupos, XML, DI) con MI rango A o B por archivo, y src sin avisos C901/PLR0911/PLR0912/PLR0915, sin cambiar ninguna salida.

## Scope

_State what is in scope and what is out of scope._

Dentro: mover y partir funciones; objetos de datos donde ayuden. Fuera: cambiar el XML o el layout producidos.

## Implementation Path

_Outline the expected implementation route or affected surface._

Medir con radon mi -s y ruff --select C901,PLR0911,PLR0912,PLR0915; partir; comparar byte a byte las salidas bpmn de todas las fixtures contra la base.

## Validation

_List the checks required before this task can close._

- pytest tests/visual

## Done When

_Name the observable condition that makes the task complete._

radon mi sin rango C en src, ruff de diseño limpio, salidas byte a byte iguales, pruebas de área verdes.
