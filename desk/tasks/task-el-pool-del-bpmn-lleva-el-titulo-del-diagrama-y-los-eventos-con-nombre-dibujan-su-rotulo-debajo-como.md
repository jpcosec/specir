---
sldb:
  by: agent
  at: '2026-12-12T12:20:58Z'
  authority: generated
  via: create_document
id: task-el-pool-del-bpmn-lleva-el-titulo-del-diagrama-y-los-eventos-con-nombre-dibujan-su-rotulo-debajo-como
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

# El pool del BPMN lleva el título del diagrama y los eventos con nombre dibujan su rótulo debajo, como spec2viz

## Rationale

_Explain why this task exists or the business driver behind it._

ftcourier (herdr, tras regenerar con 4d95480 en su #116): en rendered/datos/flujo-de-datos.bpmn (spec specs/datos/flujo-de-datos.yml; igual en negocio/agente-de-cobranza y flujo-cobranza-actual), contra su commit bb3de1d: (1) bpmn:participant no tiene name, y spec2viz ponía el título del diagrama ('Flujo de datos: de Bejerman al aviso'); (2) StartEvent_inicio y EndEvent_recibe_aviso no tienen BPMNLabel, y spec2viz dibujaba el rótulo debajo del evento. Referencia: 255b27b en origin/legacy.

## Goal

_Describe the concrete result this task must produce._

Que el participant del pool tenga como name el título del diagrama y que los eventos de inicio y fin con nombre tengan su BPMNLabel debajo, en el plano principal y en subprocesos.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/visual/renderers/bpmn.py y tests/visual/test_bpmn.py. Fuera: otros renderers.

## Implementation Path

_Outline the expected implementation route or affected surface._

Ver en origin/legacy cómo se ponía el name del participant y la BPMNLabel de los eventos; aplicarlo sin mover lanes ni anotaciones; prueba sintética.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/visual/test_bpmn.py

## Done When

_Name the observable condition that makes the task complete._

Una actividad sintética con título y eventos con nombre produce un participant con ese name y una BPMNLabel bajo cada evento con nombre, y las pruebas de BPMN siguen pasando.
