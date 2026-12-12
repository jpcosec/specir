---
sldb:
  by: agent
  at: '2026-12-12T08:50:56Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: ftcourier
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-12T05:32:01'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T05:50:55'
# why the note was acknowledged; empty when no reason was given
ack_reason: tarea de paridad de eventos start/end en actividad; validate es sldb notations
  validate
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir render de ftcourier no sale igual que spec2viz

_Describe the incoming message with enough evidence to triage._

Migré make specs de ftcourier a specir (rama loop/implementables, commit 7b534cf). Todos los rendered/ cambiaron aunque sus specs no. Diferencias en mermaid, p. ej. rendered/datos/flujo-de-datos.mmd (spec specs/datos/flujo-de-datos.yml): (1) agrega nodos __start([Start]) y __end([End]) con su arista, que el spec no declara; (2) los eventos de inicio y fin del spec (inicio, recibe_aviso) pierden la forma de estadio ([...]) y salen como rectángulo. Igual en specs/negocio/*.yml. Además 'specir diagram validate' ya no existe: usé 'sldb notations validate <spec>'; confirmar que es el reemplazo. Para responder: ftcourier no está en el registro de desks.
