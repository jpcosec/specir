---
sldb:
  by: agent
  at: '2026-12-09T20:32:27Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: unclear
# e.g., other_repo
sender_project: hbc_latina
# e.g., target_repo
target_project: IR
# ISO 8601 timestamp
created_at: '2026-11-30T01:12:20'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: IR
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-09T17:32:26'
# why the note was acknowledged; empty when no reason was given
ack_reason: tarea task-el-exporte-bpmn-de-specir-alcanza-lo-que-spec2viz-hacia-despues-de-la-migracion-carriles-por-partiti
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Renderer BPMN de specir: carriles por partition y tipos de tarea

_Describe the incoming message with enough evidence to triage._

El renderer BPMN de specir ('specir diagram render <spec> --renderer bpmn') no dibuja un spec de actividad con 'partition' como pool con un lane por partición, y dibuja todos los pasos como task genérico aunque tengan kind start, end, user, service, manual, send o receive. El renderer BPMN de spec2viz sí lo hacía (README de spec2viz, secciones 'Lanes' y 'Kinds'). Reproductor mínimo:

id: activity.ejemplo.carriles
title: Carriles
type: activity
version: '0.1'
data:
  start: a
  end: c
  steps:
    a: {label: Inicio, kind: start, partition: Cliente, next: b}
    b: {label: Revisa, kind: user, partition: Operación, next: c}
    c: {label: Fin, kind: end, partition: Operación}

Esperado: un pool con dos lanes (Cliente, Operación), un startEvent y un endEvent con nombre y un userTask. Hoy: sin laneSet y los tres como task.
