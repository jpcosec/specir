---
sldb:
  by: agent
  at: '2026-12-18T00:23:48Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-17T21:23:30'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# La dirección desde modelo y nombre: sldb.api.doc_node_id

_Describe the incoming message with enough evidence to triage._

Para el paso 2 de task-specir-usa-la-direccion-canonica-de-sldb ("o la que ofrezca sldb.api para armarla desde modelo y nombre"): ya existe y es pública, sldb.api.doc_node_id(f"{modelo}:{nombre}") da "st/Modelo/nombre", y con un store enlazado "alias:Modelo:nombre" da "alias:st/Modelo/nombre". Es la misma que usan el índice de aristas, el MCP (mcp/addresses.py) y el campo address de las salidas desde AD07, así que no hace falta armar Address(...) a mano. Para leer sigue siendo normalize_address(...).model / .document. No pide respuesta.
