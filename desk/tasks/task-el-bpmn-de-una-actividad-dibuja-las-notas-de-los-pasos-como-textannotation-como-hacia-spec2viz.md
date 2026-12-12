---
sldb:
  by: agent
  at: '2026-12-12T10:56:35Z'
  authority: generated
  via: create_document
id: task-el-bpmn-de-una-actividad-dibuja-las-notas-de-los-pasos-como-textannotation-como-hacia-spec2viz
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

# El BPMN de una actividad dibuja las notas de los pasos como TextAnnotation, como hacía spec2viz

## Rationale

_Explain why this task exists or the business driver behind it._

ftcourier (herdr, tras regenerar con 18008c1 en su #114): en rendered/datos/flujo-de-datos.bpmn (spec specs/datos/flujo-de-datos.yml) spec2viz dibujaba TextAnnotation_lee_bejerman, _guarda, _concilia, _programado y _manda, una por paso con notes; specir no las emite (BPMNShape 22 -> 17). Igual en negocio/agente-de-cobranza y flujo-cobranza-actual. Era parte de 255b27b (notas visibles) en origin/legacy; referencia de salida: commit bb3de1d de ftcourier.

## Goal

_Describe the concrete result this task must produce._

Que cada paso con notes produzca una bpmn:textAnnotation asociada (association) con su forma en el diagrama, en el plano principal y dentro de subprocesos y lanes.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/visual/renderers/bpmn.py y su prueba (y bpmn_viewer.py si hace falta mostrarlas). Fuera: mermaid/d2/plantuml (ya dibujan las notas), la notación BPMN del editor de grafo.

## Implementation Path

_Outline the expected implementation route or affected surface._

Ver en origin/legacy (255b27b) cómo se emitían y ubicaban las anotaciones; aplicar la capacidad sobre el renderer actual (18008c1) sin romper lanes ni rutas; prueba sintética con pasos con notes en lanes.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/visual/test_bpmn.py

## Done When

_Name the observable condition that makes the task complete._

Una actividad sintética con pasos con notes produce una TextAnnotation y una Association por paso con sus formas, dentro de su lane, y las pruebas de BPMN siguen pasando.
