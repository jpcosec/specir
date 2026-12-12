---
sldb:
  by: agent
  at: '2026-12-12T21:44:45Z'
  authority: generated
  via: create_document
id: task-los-exportes-de-un-diagrama-state-no-fallan-en-json-y-dibujan-compuestos-acciones-e-inicial-interna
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

# los exportes de un diagrama state no fallan en json y dibujan compuestos, acciones e inicial interna

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de Chatbot_Infra 20261202-020219 (puntos 6-8): specir diagram render <spec state> --renderer json falla con TypeError (JsonRenderer / with_provenance); plantuml no dibuja estados compuestos; mermaid omite la acción (/ efecto) de una transición y la inicial interna de un compuesto; y conviene documentar que la clave on de una transición va entre comillas en YAML.

## Goal

_Describe the concrete result this task must produce._

Que un spec state con compuestos, acciones e inicial interna salga completo en json, plantuml y mermaid, y que la ayuda avise de las comillas en on.

## Scope

_State what is in scope and what is out of scope._

Dentro: renderers json, plantuml y mermaid para state (view_* y los de IR que sigan en uso), with_provenance, skill/ayuda; pruebas con un spec state sintético. Fuera: nuevas construcciones del modelo state (regiones paralelas, historia, resultado de final: son de sldb).

## Implementation Path

_Outline the expected implementation route or affected surface._

Reproducir el TypeError con un spec state mínimo. Revisar cómo llega la acción y el initial interno a la vista resuelta (data.on/guard/action, data.initial).

## Validation

_List the checks required before this task can close._

- pytest tests/visual

## Done When

_Name the observable condition that makes the task complete._

Un spec state sintético con un compuesto, su inicial interna y una transición con acción sale sin error en json, plantuml (con el compuesto) y mermaid (con la acción y la inicial interna).
