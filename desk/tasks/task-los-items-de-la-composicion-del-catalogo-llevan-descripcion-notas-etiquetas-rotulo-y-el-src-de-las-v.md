---
sldb:
  by: agent
  at: '2026-12-14T19:34:00Z'
  authority: generated
  via: create_document
id: task-los-items-de-la-composicion-del-catalogo-llevan-descripcion-notas-etiquetas-rotulo-y-el-src-de-las-v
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

# los ítems de la composición del catálogo llevan descripción, notas, etiquetas, rótulo y el src de las vistas sin spec

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 76f0dc6e1 hace que surface muestre del ítem seleccionado descripción, notas, etiquetas con filtro, rótulo y navegación, y decidió (w6Y:p2, 2026-12-14) que una vista solo-src (imagen/mmd/puml) se muestra en línea, solo lectura. La composición de specIR hoy solo trae id, title y diagram_type.

## Goal

_Describe the concrete result this task must produce._

CatalogDiagram suma campos opcionales description, notes, tags, label, nav y src; specir catalog compose los llena desde cada CatalogItem; una vista sin spec entra como ítem con su src (ruta relativa al proyecto) en vez de quedar fuera.

## Scope

_State what is in scope and what is out of scope._

Dentro: specir/models/catalog_composition.py, specir/visual/catalog/compose.py, sus pruebas. Fuera: surface (sldb 76f0dc6e1), la semilla de install.

## Implementation Path

_Outline the expected implementation route or affected surface._

Campos opcionales con default vacío para no romper la forma que surface ya acepta; compose los copia del loader; el src se guarda relativo a la raíz del proyecto.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_catalog_composition.py tests/test_catalog_compose_cli.py

## Done When

_Name the observable condition that makes the task complete._

Con un vistas.yml sintético con una vista con desc, notas, tags y lbl, y otra solo-src, la composición los trae y sigue pasando la comprobación estructural de surface; segunda corrida no-op; ruff y lizard -C 15 limpios.
