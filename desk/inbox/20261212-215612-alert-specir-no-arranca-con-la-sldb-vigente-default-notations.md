---
sldb:
  by: agent
  at: '2026-12-14T23:31:26Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-12T21:56:12'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T20:31:09'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Resuelta: specIR ya no importa DEFAULT_NOTATIONS de sldb (sus notaciones
  viven en specir.own_notations); la causa era una sldb vieja en robocop2, corregida
  por 20261213-013122.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir no arranca con la sldb vigente (DEFAULT_NOTATIONS)

_Describe the incoming message with enough evidence to triage._

specir --version (y cualquier subcomando) sale con ImportError: cannot import name DEFAULT_NOTATIONS from sldb.notations, con la sldb instalada hoy en editable desde su checkout. Reproducir: instalar specir y sldb al día y correr specir --version. Pedido: que specir funcione con la sldb vigente (o fije la versión compatible de sldb en su dependencia).
