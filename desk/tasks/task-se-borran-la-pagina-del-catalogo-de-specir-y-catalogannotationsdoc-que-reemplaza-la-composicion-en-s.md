---
sldb:
  by: agent
  at: '2026-12-14T19:00:35Z'
  authority: generated
  via: save_document_payload
id: task-se-borran-la-pagina-del-catalogo-de-specir-y-catalogannotationsdoc-que-reemplaza-la-composicion-en-s
status: draft
summary: 'Decisión de coordinación (2026-12-13): NO se borra hasta que surface muestre
  la composición del catálogo (tarea hermana) y pueda exportarla; borrar antes deja
  a specIR sin forma de ver su catálogo. Condición para ejecutarla: surface abre la
  composición sembrada por specir install con la lista por categoría, el diagrama
  y el documento del nodo.'
tags: []
current_node: ritual-execution
history: []
references:
- sldb:451660077 contrato de editores decidido (w6Y:p2 2026-12-14)
- sldb:0eaf547d1 surface monta la composición (bloqueo; t188, sldb 8126f8897, en curso)
- 05a8de0 specIR siembra la composición del catálogo
- '2026-12-14: ningún store.yaml local ni de robocop2 (proyectos, SLDB_1, AntonIA,
  /mnt/ssd/repos) registra CatalogAnnotationsDoc; no hay anotaciones guardadas en
  stores que migrar, solo las del localStorage de cada navegador'
depends_on:
- task-specir-install-siembra-la-composicion-de-la-pantalla-del-catalogo-como-documento-del-store
pills: []
files: []
pointers: []
task_type: task.refactor
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# se borran la página del catálogo de specIR y CatalogAnnotationsDoc, que reemplaza la composición en surface

## Rationale

_Explain why this task exists or the business driver behind it._

BLOQUEADA hasta que exista la composición del catálogo en surface y la exportación de una composición entera (pedidos en los inbox de sldb y de graph_ui del 2026-11-25). Plan desk/drawer/plans/specir-plugin-de-sldb/ y decisión docs/decisiones/specir-es-un-plugin-de-sldb.md (JP, 2026-11-25). Nodo R4. src/specir/visual/catalog/ son 1.054 líneas que arman una página HTML: specIR no dibuja.

## Goal

_Describe the concrete result this task must produce._

Que el catálogo se vea y se exporte solo desde surface.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/visual/catalog/, el comando specir catalog build, CatalogAnnotationsDoc, sus pruebas y recursos. Fuera: el catálogo como datos (qué diagramas hay y en qué categoría), que se queda; y las anotaciones ya guardadas, que no se borran sin decir a dónde pasan.

## Implementation Path

_Outline the expected implementation route or affected surface._

Antes de borrar, comprobar que la composición muestra lo mismo que la página y que se puede exportar. Decir qué pasa con las anotaciones existentes de CatalogAnnotationsDoc: se migran a las anotaciones del editor o se informa a JP.

## Validation

_List the checks required before this task can close._

- ! test -e src/specir/visual/catalog
- python -m pytest -q

## Done When

_Name the observable condition that makes the task complete._

No existe src/specir/visual/catalog/, specir no ofrece catalog build y dice dónde se ve el catálogo, ninguna anotación guardada se pierde, y la suite pasa.
