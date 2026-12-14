---
sldb:
  by: agent
  at: '2026-12-14T23:31:02Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-13T01:31:22'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T20:30:48'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Resuelta: la propia nota corrige la alerta 20261212-215612; era el checkout
  viejo de sldb en /mnt/ssd/herramientas (p2 lo actualizó). Sin cambio en specIR.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Corrección: specir funciona; era la instalación de robocop2

_Describe the incoming message with enough evidence to triage._

Corrección a la alerta 20261212-215612 (DEFAULT_NOTATIONS): specir funciona. El fallo era la instalación de robocop2: la herramienta uv de specir importa sldb de un checkout viejo (/mnt/ssd/herramientas/sldb, HEAD separado); con uv run --with-editable de SLDB_1/sldb y SLDB_1/specir arranca bien. Se puede cerrar esa alerta. Sigue abierto el pedido del 11-12: renderizar una wiki sldb a HTML desde sus vistas.
