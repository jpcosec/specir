FILE:desk/tasks/task-mc-m1b-como-se-verifica-lo-que-no-se-ancla.md
---
sldb:
  by: agent
  at: '2026-12-17T14:25:38Z'
  authority: generated
  via: create_document
id: task-mc-m1b-como-se-verifica-lo-que-no-se-ancla
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/README.md
depends_on:
- task-mc-m0-cerrar-lo-abierto
pills:
- pill-guardrail-el-spec-no-repite-el-codigo
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
files:
- docs/modelo/deskops.md
pointers: []
task_type: task.decision
phase: mc-f1
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1b como se verifica lo que no se ancla

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: arquitecturas, estilos de interfaz y ADR no siempre se pueden anclar, y hay que ver cómo funciona cada uno. La puerta a implementado (M1f) necesita esa respuesta.

## Goal

_Describe the concrete result this task must produce._

Cada clase del spec tiene declarada una de las formas de verificarse.

## Scope

_State what is in scope and what is out of scope._

La decisión, escrita en docs/modelo/deskops.md. Fuera: implementarla.

## Implementation Path

_Outline the expected implementation route or affected surface._

Propuesta a JP, con un ejemplo de cada una: (1) ancla, para lo que tiene código que lo implementa: operación, entidad, política, pantalla; (2) regla sobre el grafo, para arquitectura: qué pieza puede depender de cuál; (3) por sus partes, para un estilo o un documento compuesto: está implementado cuando lo están los elementos que lo forman; (4) aceptación de una persona, para un ADR o un objetivo de negocio. JP acepta, corrige o agrega.

## Validation

_List the checks required before this task can close._

- docs/modelo/deskops.md tiene la tabla clase por clase con su forma de verificarse

## Done When

_Name the observable condition that makes the task complete._

JP aceptó la tabla y ninguna clase de specir/onto queda sin forma de verificarse.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1b-como-se-verifica-lo-que-no-se-ancla: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

