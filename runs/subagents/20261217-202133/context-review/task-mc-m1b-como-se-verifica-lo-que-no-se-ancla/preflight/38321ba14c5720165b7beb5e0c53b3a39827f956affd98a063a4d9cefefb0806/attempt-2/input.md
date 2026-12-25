FILE:desk/tasks/task-mc-m1b-como-se-verifica-lo-que-no-se-ancla.md
---
sldb:
  by: agent
  at: '2026-12-17T14:37:47Z'
  authority: generated
  via: save_document_payload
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

Cada clase de la ontología de specIR declara cómo se verifica un elemento suyo.

## Scope

_State what is in scope and what is out of scope._

Una tabla en docs/modelo/deskops.md con una fila por clase declarada en packages/specir/onto/src/specir/onto.clj de kimun-plugin-specir, más las cuatro que vienen y no se anclan: arquitectura, estilo, ADR y objetivo de negocio. Fuera: implementarla (es M1f).

## Implementation Path

_Outline the expected implementation route or affected surface._

1. Llenar la tabla con una propuesta, usando una de estas formas y un ejemplo real del blog en cada fila: ancla (tiene código que lo implementa); regla sobre el grafo (arquitectura: qué pieza puede depender de cuál); por sus partes (estilo o documento compuesto: se cumple cuando se cumplen todos los elementos que lo forman); aceptación de una persona (ADR, objetivo de negocio). 2. Mostrársela a JP en Plannotator. JP puede cambiar filas o agregar una forma nueva. 3. Dejar en el documento la versión que JP aceptó y registrar el recibo owner.

## Validation

_List the checks required before this task can close._

- docs/modelo/deskops.md tiene la tabla clase por clase con su forma de verificarse

## Done When

_Name the observable condition that makes the task complete._

JP aceptó la tabla y ninguna clase de onto.clj queda sin fila.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1b-como-se-verifica-lo-que-no-se-ancla: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

