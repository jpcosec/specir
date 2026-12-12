---
sldb:
  by: agent
  at: '2026-12-12T16:14:12Z'
  authority: generated
  via: create_document
id: task-el-extract-de-pantallas-usa-los-facts-de-rutas-y-enlaces-de-sldb-cada-pantalla-trae-su-ruta-y-link-n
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

# el extract de pantallas usa los facts de rutas y enlaces de sldb: cada pantalla trae su ruta y Link/NavLink navegan

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 84f0a3b28: code_facts de TS/JS trae routes (Route path, componente del element, archivo, línea) y links (Link/NavLink to literal). Hasta ahora el extract de pantallas (IFML, 322ae8f en la pila) dejaba la route de cada pantalla desconocida y creaba la pantalla destino desde la ruta literal de navigate(), porque esos hechos no existían (nota de specir a sldb, tarea sldb 273289a6e).

## Goal

_Describe the concrete result this task must produce._

Que la pantalla de un componente lleve la ruta que la sirve y que un Link/NavLink con to literal dé navigates_to hacia la pantalla de esa ruta, sin pantallas duplicadas por ruta.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/extract/react_tsx.py (mapeo routes -> InterfaceScreenDoc.route, links -> navigates_to; navigate() literal resuelve a la pantalla servida por esa ruta si existe), la fixture blog_frontend con <Route> y <Link>, sus pruebas. Fuera: leer TSX desde specIR (solo facts de sldb), cambiar sldb.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer la forma exacta en sldb tests/code/test_ts_jsx_routes_links.py. Una ruta sin componente conocido sigue declarada en desconocidos.

## Validation

_List the checks required before this task can close._

- pytest tests/extract/test_frontend_extraction.py tests/models/test_screens_and_navigation.py tests/notations/test_ifml_notation.py

## Done When

_Name the observable condition that makes the task complete._

Sobre blog_frontend: cada pantalla con Route tiene su route; un Link to='/posts' da navigates_to a la pantalla de PostsPage; no hay dos pantallas para la misma ruta.
