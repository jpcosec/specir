---
sldb:
  by: agent
  at: '2026-12-17T19:35:59Z'
  authority: generated
  via: create_document
id: task-mc-m7-specir-deja-de-usar-sldb
status: draft
summary: ''
tags:
- topic:modelo-coherente
- system:kimun
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- desk/drawer/plans/modelo-coherente/decisiones.md
depends_on:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- task-mc-m5-documentos-por-composicion
pills: []
files: []
pointers: []
task_type: task.aggregate
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M7 specir deja de usar sldb

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: todo specIR vive en kimun, con sldb solo como origen de la mudanza. Mezclar los dos perjudica la calidad del producto.

## Goal

_Describe the concrete result this task must produce._

specIR funciona sin sldb: declara, extrae, verifica y proyecta sobre kimun.

## Scope

_State what is in scope and what is out of scope._

Lo que queda sobre sldb en src/specir (modelos, extracción, impacto, catálogo, visual, MCP e instalación) y packages/specir/readers del plugin. Cada parte se porta o se retira con su motivo. Fuera: el desk de specIR, que es de deskops, y la mudanza de deskops y graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

Sus micro se redactan al cerrar M3 y M5, que muestran qué falta. Lo primero es una tabla con cada módulo de src/specir: qué hace, quién lo usa y si kimun ya lo cubre. Paridad es la misma capacidad con un test de aceptación, no el mismo código. El lector de stores de sldb se borra al final, cuando ningún repo de los que usan specIR tenga su spec en sldb. No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review.

## Validation

_List the checks required before this task can close._

- grep -rn "sldb" src/specir no encuentra imports
- la suite completa de specIR pasa en un entorno sin sldb instalado

## Done When

_Name the observable condition that makes the task complete._

specIR se instala y pasa su suite sin sldb, y cada capacidad que tenía quedó portada con su test o retirada con su motivo.
