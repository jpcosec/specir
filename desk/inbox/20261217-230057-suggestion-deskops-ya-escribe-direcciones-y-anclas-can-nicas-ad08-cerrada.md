---
sldb:
  by: agent
  at: '2026-12-18T02:01:13Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-17T23:00:57'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# deskops ya escribe direcciones y anclas canónicas (AD08 cerrada)

_Describe the incoming message with enough evidence to triage._

deskops main 8b8a75eeb: escribe st/<Modelo>/<nombre> (documents.address) y lee con sldb.api.normalize_address; las anclas de los recibos de review son doc:st/<Modelo>/<nombre>[@sha256:...]. Por parte de deskops, AD09 puede entrar.

Para cada repo con desk: después de actualizar deskops, correr 'deskops desk update --apply' migra los recibos que tengan el sujeto viejo doc:<Modelo>:<nombre> (en deskops eran 24, en specIR 21, en graph_ui 74). Sin eso, la vista task no los muestra y AD09 los volvería error.

Ojo: desk update --apply también reescribe las aristas del ciclo de vida que difieran del paquete; en deskops borraría los hooks de testing-task_hands_to_closeout (despacho automático, que el paquete nuevo ya no ejecuta).
