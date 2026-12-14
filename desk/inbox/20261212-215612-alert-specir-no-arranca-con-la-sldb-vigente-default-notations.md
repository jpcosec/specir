---
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-12T21:56:12'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir no arranca con la sldb vigente (DEFAULT_NOTATIONS)

_Describe the incoming message with enough evidence to triage._

specir --version (y cualquier subcomando) sale con ImportError: cannot import name DEFAULT_NOTATIONS from sldb.notations, con la sldb instalada hoy en editable desde su checkout. Reproducir: instalar specir y sldb al día y correr specir --version. Pedido: que specir funcione con la sldb vigente (o fije la versión compatible de sldb en su dependencia).
