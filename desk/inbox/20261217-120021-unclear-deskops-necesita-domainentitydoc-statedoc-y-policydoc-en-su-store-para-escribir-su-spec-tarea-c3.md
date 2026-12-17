---
sldb:
  by: agent
  at: '2026-12-17T15:00:33Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-17T12:00:21'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# deskops necesita DomainEntityDoc, StateDoc y PolicyDoc en su store para escribir su spec (tarea C3)

_Describe the incoming message with enough evidence to triage._

La tarea C3 de deskops escribe su spec como datos con esos tres modelos de specIR, pero el store de deskops no los tiene. ¿Instalo el paquete specir en el store de deskops (specir-install --store deskops/.sldb), o specIR prefiere otra vía? El store de deskops está federado con otros repos.
