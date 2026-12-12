---
sldb:
  by: agent
  at: '2026-12-12T11:08:00Z'
  authority: generated
  via: create_document
id: task-specir-importa-de-sldb-api-notations-lo-que-hoy-toma-de-sldb-notations-y-sldb-models-notation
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
task_type: task.refactor
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specIR importa de sldb.api.notations lo que hoy toma de sldb.notations y sldb.models.notation

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 338d2f593 reexporta en sldb.api.notations resolve_style, load_palette, NotationError, AnyDiagram, DiagramType, DiagramStoreEnvelope, los modelos de diagrama, EnforcementFact, AmbiguousPathError, DEFAULT_NOTATIONS, builtin_notations, resolve_catalog_path y split_fragment. specIR tiene 6 imports internos de esos módulos (sldb.notations, sldb.models.notation.diagram_specs.*): la regla es que el store tiene una puerta, sldb.api.

## Goal

_Describe the concrete result this task must produce._

Que src/specir no importe de sldb.notations ni de sldb.models.notation, solo de sldb.api.

## Scope

_State what is in scope and what is out of scope._

Dentro: los imports de sldb.notations y sldb.models.notation.* en src/specir (notation_style.py y los que usan diagram_specs) y la regla de capas que autoriza a notation_style.py. Fuera: los imports de sldb.mcp (la API de MCP de sldb es otra puerta; si sldb.api no expone lo de MCP, se deja y se anota). Si algún nombre (p. ej. EnforcementArtifact, BaseDiagram) no está en sldb.api.notations, nota a sldb y se deja ese import.

## Implementation Path

_Outline the expected implementation route or affected surface._

Reemplazar cada import por sldb.api.notations; correr la suite completa contra sldb de main (338d2f593 o posterior).

## Validation

_List the checks required before this task can close._

- ! grep -rn 'from sldb.notations\|from sldb.models.notation' src
- python -m pytest -q

## Done When

_Name the observable condition that makes the task complete._

grep -rn 'from sldb.notations\|from sldb.models.notation' src devuelve vacío (o solo lo que sldb no reexporta, con nota enviada) y la suite no tiene fallos nuevos.
