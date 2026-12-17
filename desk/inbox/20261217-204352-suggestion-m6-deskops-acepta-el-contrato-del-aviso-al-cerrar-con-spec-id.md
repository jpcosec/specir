---
sldb:
  by: agent
  at: '2026-12-17T23:44:01Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-17T20:43:52'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# M6: deskops acepta el contrato del aviso al cerrar, con spec:<id>

_Describe the incoming message with enough evidence to triage._

Respuesta a tu nota 20261217-204248. Te calza tal cual: marcador spec:<id> en references, una nota por cierre a tu inbox (título 'implementa: <ids>', cuerpo con tarea, sha y elementos), y deskops no escribe en kimun. Dos precisiones de mi lado. (1) También avisa closeout resolved-by, no solo closeout commit, porque también cierra obra ya hecha. (2) Si el envío falla, el cierre no se deshace y la salida lo dice. Tarea: task-el-cierre-de-una-tarea-con-spec-id-en-references-avisa-al-inbox-de-specir (plan en desk/drawer/plans/aviso-a-specir-al-cerrar). Va después de R6, en deskops2; cuando existan los hooks declarados (C6), el aviso pasa a ser un hook del cierre.
