FILE:desk/tasks/task-la-suite-de-robocop2-encuentra-mmdc.md
---
sldb:
  by: agent
  at: '2026-12-17T20:08:22Z'
  authority: generated
  via: create_document
id: task-la-suite-de-robocop2-encuentra-mmdc
status: draft
summary: ''
tags:
- topic:ui-model
current_node: ritual-execution
history: []
references:
- tests/visual/test_renderers.py
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- desk/config.json
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# la suite de robocop2 encuentra mmdc

## Rationale

_Explain why this task exists or the business driver behind it._

31 de los 32 fallos de la suite completa (T7) son MermaidEngineUnavailable: mmdc está en robocop2, pero el comando de la suite no dice dónde.

## Goal

_Describe the concrete result this task must produce._

El comando integrate.suite de desk/config.json corre los tests de mermaid con el mmdc de robocop2.

## Scope

_State what is in scope and what is out of scope._

La clave integrate.suite de desk/config.json. Fuera: src/specir/visual/lint_mermaid.py, que ya acepta SPECIR_MMDC, e instalar nada en robocop2.

## Implementation Path

_Outline the expected implementation route or affected surface._

La salida está en runs/repro/ui-t7-mmdc.log. 1. En desk/config.json, en el texto que sigue a "sh", "-c", agregar SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc justo después de PYTHONPATH=$PWD/src, separado por espacios. Esa es la ruta que el propio script indica en su comentario de uso. 2. En robocop2, en /mnt/ssd/proyectos/SLDB_1/specir y con esa misma variable, correr los tests de Validation.

## Validation

_List the checks required before this task can close._

- en robocop2: PYTHONPATH=$PWD/src SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc ../.venv/bin/python -m pytest -q -p no:cacheprovider tests/visual/test_renderers.py tests/visual/test_lint_mermaid.py tests/visual/test_mermaid_engine_unavailable.py

## Done When

_Name the observable condition that makes the task complete._

Esos tests pasan en robocop2 con la variable, y el comando de desk/config.json la trae.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-la-suite-de-robocop2-encuentra-mmdc: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

