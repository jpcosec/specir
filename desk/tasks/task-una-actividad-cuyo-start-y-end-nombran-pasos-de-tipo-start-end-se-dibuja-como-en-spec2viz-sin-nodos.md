---
sldb:
  by: agent
  at: '2026-12-12T08:50:48Z'
  authority: generated
  via: create_document
id: task-una-actividad-cuyo-start-y-end-nombran-pasos-de-tipo-start-end-se-dibuja-como-en-spec2viz-sin-nodos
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

# Una actividad cuyo start y end nombran pasos de tipo start/end se dibuja como en spec2viz: sin nodos sintéticos y con forma de evento

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de ftcourier 20261212-053201: al migrar make specs de spec2viz a specir, todos los rendered/ cambiaron sin cambiar los specs. En mermaid, una actividad con data.start: inicio y data.end: recibe_aviso, donde esos pasos tienen kind start/end, sale con __start([Start]) y __end([End]) agregados y los pasos inicio y recibe_aviso como rectángulos; spec2viz los dibujaba como estadios ([...]) sin nodos extra. Paridad = mismas capacidades (decisión paridad-por-capacidades), no bytes iguales.

## Goal

_Describe the concrete result this task must produce._

Que cuando start o end nombran un paso que existe, ese paso sea el evento (sin __start/__end sintéticos) y que los pasos de kind start/end tengan forma de evento en mermaid, d2, plantuml y bpmn.

## Scope

_State what is in scope and what is out of scope._

Dentro: los renderers de actividad de src/specir/visual/renderers/ y sus pruebas. Fuera: specs de consumidores, otros tipos de diagrama, el comando validate (es de sldb: sldb notations validate).

## Implementation Path

_Outline the expected implementation route or affected surface._

Comparar con el renderer de spec2viz en la rama legacy de jpcosec/specir para ver la regla de entonces; aplicar la misma capacidad en los cuatro renderers; prueba sintética con una actividad cuyo start/end son pasos kind start/end, más el caso existente de start/end que no son pasos.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/visual/test_renderers.py tests/visual/test_bpmn.py

## Done When

_Name the observable condition that makes the task complete._

Una actividad sintética con start/end como pasos kind start/end se dibuja sin __start/__end y con esos pasos como eventos en los cuatro formatos; las pruebas existentes siguen pasando.
