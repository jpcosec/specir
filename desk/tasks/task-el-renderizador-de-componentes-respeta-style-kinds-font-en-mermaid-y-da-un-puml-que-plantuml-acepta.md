---
sldb:
  by: agent
  at: '2026-12-15T07:30:39Z'
  authority: generated
  via: create_document
id: task-el-renderizador-de-componentes-respeta-style-kinds-font-en-mermaid-y-da-un-puml-que-plantuml-acepta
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

# el renderizador de componentes respeta style.kinds font en mermaid y da un puml que PlantUML acepta con etiquetas con dos puntos y comas

## Rationale

_Explain why this task exists or the business driver behind it._

Alerta 20261215-001112-alert-renderizador-de-componentes-1-mermaid-ignora-style-kinds-font-y-esc (vista desde MEPU, specs/modelo/componentes.yml): (1) mermaid ignora style.kinds.*.font y escribe color:#e6edf3 fijo, texto blanco sobre relleno claro; (2) --renderer plantuml da un .puml que PlantUML 1.2026.2 rechaza en la linea 4 (component dentro de package con etiqueta larga con dos puntos y comas).

## Goal

_Describe the concrete result this task must produce._

Un spec de componentes con style.kinds.<kind>.font y un componente dentro de package con etiqueta 'Motor: reglas, avisos y cola' renderiza en mermaid con el color de fuente declarado (o contraste calculado si no se declara) y en plantuml con un .puml valido.

## Scope

_State what is in scope and what is out of scope._

src/specir/visual/renderers/view_mermaid.py, view_plantuml.py (o donde se arme el componente) y tests/visual.

## Implementation Path

_Outline the expected implementation route or affected surface._

Spec sintetico que reproduzca ambos casos; en plantuml, citar la etiqueta (component "..." as id) o escaparla; en mermaid, tomar font de la vista resuelta (sldb ya entrega font de style.kinds, 02adbe749).

## Validation

_List the checks required before this task can close._

- pytest tests/visual en rama y base.

## Done When

_Name the observable condition that makes the task complete._

Tests: el classDef mermaid usa el color declarado; el .puml pasa plantuml -syntax (o el parser que haya) o al menos cita la etiqueta; salida del resto de specs sin cambios.
