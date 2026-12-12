---
sldb:
  by: agent
  at: '2026-12-12T18:48:06Z'
  authority: generated
  via: create_document
id: task-la-notacion-bpmn-de-specir-dibuja-el-evento-de-inicio-como-circulo-hueco-y-da-glifo-propio-a-eventos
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

# la notación BPMN de specIR dibuja el evento de inicio como círculo hueco y da glifo propio a eventos intermedios y tareas tipadas

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 5a37f99b5: SHAPES tiene circle (hueco) y una notación elige glifo e icono por un atributo de tipo del nodo con predicados where (sldb tests/notations/test_circle_shape_and_type_glyphs.py). La notación BPMN de specIR (data/notations/bpmn.yml, 3ec27e7) dibujaba el evento de inicio con filled-circle y mandaba eventos intermedios (timer, message) y tareas tipadas (user, service, script...) al glifo task, porque esas dos cosas faltaban en sldb (nota de specir, tarea sldb 273289a6e).

## Goal

_Describe the concrete result this task must produce._

Que la notación BPMN de specIR se acerque a BPMN 2.0: inicio como círculo hueco y un glifo por tipo de evento intermedio y de tarea, solo con datos en bpmn.yml.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/data/notations/bpmn.yml; los atributos de tipo que ya usan los specs de actividad de specIR y el exporte BPMN XML (mirar qué campo distingue timer/message y user/service/script en bpmn.py); prueba de resolución. Fuera: código por notación, cambiar sldb, el exporte XML.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer el test de sldb y bpmn.py para los nombres de atributo. Glifos con where sobre ese atributo, antes del glifo genérico; iconos de los que sldb ya trae (sldb notations list / validate dice cuáles existen).

## Validation

_List the checks required before this task can close._

- pytest tests/notations/test_bpmn_notation.py tests/test_install.py

## Done When

_Name the observable condition that makes the task complete._

Una actividad sintética con un evento timer, uno message, una tarea user y una service se resuelve con la notación bpmn de specIR, strict y sin huecos, y cada nodo cae en su glifo; el inicio usa circle.
