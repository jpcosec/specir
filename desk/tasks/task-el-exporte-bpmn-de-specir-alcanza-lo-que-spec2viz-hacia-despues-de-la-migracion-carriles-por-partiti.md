---
sldb:
  by: agent
  at: '2026-12-09T20:32:12Z'
  authority: generated
  via: create_document
id: task-el-exporte-bpmn-de-specir-alcanza-lo-que-spec2viz-hacia-despues-de-la-migracion-carriles-por-partiti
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

# El exporte BPMN de specir alcanza lo que spec2viz hacía después de la migración: carriles por partition (también dentro de subprocesos), tipos de paso y rutas

## Rationale

_Explain why this task exists or the business driver behind it._

spec2viz se retira y su checkout se borra (JP, 2026-12-09). Tres commits de spec2viz quedaron fuera de la migración a specIR y solo viven en la rama legacy de jpcosec/specir: 255b27b (carriles, rutas que no cruzan cajas, notas visibles, eventos con nombre, tipos de tarea), ca2d22a (vista inicial de un diagrama ancho) y 2f7bfa5 (guarda de un mensaje de secuencia en attributes.condition; specIR no tiene sldb_sync, así que no aplica). Lo piden tres desks: hbc_latina (nota 20261130-011220), mepu_ocs_dev (nota 20261130-134231, carriles también dentro de los subprocesos) y ftcourier (nota 20261122-215815 de la rama legacy: íconos sobre el rótulo, entradas cruzadas a un mismo fin, fin fuera de data.end en la última columna, rótulos de rama sobre líneas, letra chica en cadenas largas, sin almacén de datos).

## Goal

_Describe the concrete result this task must produce._

specir diagram render <spec activity> --renderer bpmn dibuja un pool con un lane por partition en el plano principal y en el de cada subProcess, y cada paso con su kind (start/end como evento con nombre, user, service, manual, send, receive, script, timer, message).

## Scope

_State what is in scope and what is out of scope._

Dentro: src/specir/visual/renderers/bpmn.py, bpmn_viewer.py y bpmn_palette.py, y sus pruebas, con la capacidad de 255b27b y ca2d22a (paridad por capacidad, no por código: atom-specir-cumple-capacidades-no-reproduce-el-codigo-de-spec2viz) y los puntos de ftcourier que sigan vigentes. Fuera: la notación BPMN del editor de grafo (otra tarea), 2f7bfa5 (no hay sync en specIR).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer el diff de 255b27b y ca2d22a con git show en origin/legacy; escribir primero pruebas de aceptación con el reproductor de la nota 20261130-011220 y un spec con data.groups y partition; luego el renderer.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests -k bpmn

## Done When

_Name the observable condition that makes the task complete._

Las pruebas de aceptación prueban: laneSet con un lane por partition en el plano principal y en cada subProcess; startEvent/endEvent con nombre y userTask/serviceTask/etc según kind; entradas separadas a un mismo paso; la vista inicial muestra todo el alto y el borde izquierdo.
