---
sldb:
  by: agent
  at: '2026-12-15T05:23:06Z'
  authority: generated
  via: create_document
id: task-la-skill-use-specir-documenta-ux-dictionary-ux-coverage-y-la-tool-specir-controls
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
task_type: task.docs
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# la skill use-specir documenta ux dictionary, ux coverage y la tool specir_controls

## Rationale

_Explain why this task exists or the business driver behind it._

Plan graph-ui-diccionario-de-componentes, nodo T12 (VIVO): skills/use-specir/SKILL.md no menciona el diccionario ni la cobertura.

## Goal

_Describe the concrete result this task must produce._

SKILL.md tiene una seccion corta: cuando usar ux dictionary, ux coverage y specir_controls, con un ejemplo de cada uno y que leer en la salida.

## Scope

_State what is in scope and what is out of scope._

skills/use-specir/SKILL.md y, si existe, docs de la CLI de specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer la ayuda real de los comandos (specir ux dictionary --help, ux coverage --help) y la tool en mcp_extension.py.

## Validation

_List the checks required before this task can close._

- Correr los ejemplos de la seccion.

## Done When

_Name the observable condition that makes the task complete._

grep dictionary y coverage en SKILL.md; los ejemplos corren tal cual sobre un store sintetico.
