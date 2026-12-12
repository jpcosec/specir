---
sldb:
  by: agent
  at: '2026-12-12T15:12:59Z'
  authority: generated
  via: create_document
id: task-specir-resuelve-sus-notaciones-por-nombre-desde-specir-data-notations-sin-builtin-notations-ni-defau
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

# specIR resuelve sus notaciones por nombre desde specir/data/notations, sin builtin_notations ni DEFAULT_NOTATIONS de sldb

## Rationale

_Explain why this task exists or the business driver behind it._

sldb va a retirar sus notaciones builtin (tarea sldb a6a151e34): builtin_notations() y DEFAULT_NOTATIONS de sldb.api.notations quedarán vacíos. specIR los usa en visual/catalog/views.py (tipo de diagrama -> notación por defecto, y saber si una notación existe fuera del store), los reexporta en visual/notation_style.py y los usa en tests/visual/test_cli.py. Desde f6a97da las 8 notaciones UML viven en specIR.

## Goal

_Describe the concrete result this task must produce._

Que specIR nombre y encuentre sus notaciones (las de src/specir/data/notations/) sin depender de que sldb traiga notaciones propias.

## Scope

_State what is in scope and what is out of scope._

Dentro: una función de specIR que da las notaciones de specIR por nombre (ruta al YAML de data/notations) y el mapeo tipo de diagrama -> notación por defecto, que hoy da DEFAULT_NOTATIONS de sldb; catalog/views.py, notation_style.py (quitar builtin_notations y DEFAULT_NOTATIONS de las reexportaciones) y tests/visual/test_cli.py usan eso; cuando una notación de specIR se pasa a sldb (load_notation, scratch view) se pasa la ruta del YAML, no el nombre. Fuera: cambiar sldb; el mecanismo (load_notation, resolve_view) sigue siendo de sldb.api.notations.

## Implementation Path

_Outline the expected implementation route or affected surface._

Grep de builtin_notations, DEFAULT_NOTATIONS y de nombres de notación pasados como texto a sldb. El mapeo por defecto sale de lo que hoy devuelve DEFAULT_NOTATIONS de sldb main, copiado como dato de specIR (no un if por tipo). Prueba: con sldb fingiendo builtin vacío (monkeypatch de builtin_notations a {} y DEFAULT_NOTATIONS a {}), el catálogo resuelve una vista de un spec UML de tests/visual con la notación de specIR.

## Validation

_List the checks required before this task can close._

- pytest tests/visual/test_cli.py tests/visual/test_catalog*.py tests/test_imports.py

## Done When

_Name the observable condition that makes the task complete._

Ningún archivo de specIR importa builtin_notations ni DEFAULT_NOTATIONS de sldb; con esos dos vacíos en sldb, el catálogo y test_cli pasan.
