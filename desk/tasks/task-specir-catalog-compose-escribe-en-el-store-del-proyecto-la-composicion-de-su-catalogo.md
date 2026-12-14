---
sldb:
  by: agent
  at: '2026-12-14T19:06:57Z'
  authority: generated
  via: create_document
id: task-specir-catalog-compose-escribe-en-el-store-del-proyecto-la-composicion-de-su-catalogo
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

# specir catalog compose escribe en el store del proyecto la composición de su catálogo

## Rationale

_Explain why this task exists or the business driver behind it._

sldb a1a65fb37 monta en surface una composición sembrada como documento, pero la que siembra specir install (05a8de0) lista las notaciones propias de specIR, no los diagramas del catálogo de un proyecto (su vistas.yml o diagram store). Para que la página HTML del catálogo se pueda retirar, cada proyecto necesita su composición con sus categorías y diagramas.

## Goal

_Describe the concrete result this task must produce._

specir catalog compose --config <vistas.yml|store config> --store <.sldb> crea o actualiza un CatalogCompositionDoc del proyecto con categories_from_items de sus CatalogItem (id, title, diagram_type, en el orden del loader), los paneles diagram/source y el título del catálogo, vía sldb.api; correrlo dos veces no cambia nada.

## Scope

_State what is in scope and what is out of scope._

Dentro: un comando en el CLI de specir, models/catalog_composition.py si hace falta un campo opcional (description del diagrama), pruebas sintéticas. Fuera: borrar la página HTML (otra tarea), cambiar surface o sldb, la semilla de install.

## Implementation Path

_Outline the expected implementation route or affected surface._

Cargar el catálogo con specir.visual.catalog.loader (load_catalog), armar CatalogCompositionDoc con categories_from_items, escribirlo con sldb.api (create o update con guarda de versión). Nombre del documento derivado del proyecto del catálogo.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_catalog_composition.py tests/test_catalog_compose_cli.py

## Done When

_Name the observable condition that makes the task complete._

Con un vistas.yml sintético de dos categorías y tres vistas, el store queda con un CatalogCompositionDoc cuyas categorías y diagramas son los del loader, que valida contra el modelo y que parseScreenComposition de surface acepta (misma forma que la semilla); una segunda corrida es no-op; ruff y lizard -C 15 limpios.
