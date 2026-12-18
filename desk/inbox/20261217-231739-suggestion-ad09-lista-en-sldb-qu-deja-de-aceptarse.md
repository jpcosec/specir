---
sldb:
  by: agent
  at: '2026-12-18T02:18:16Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-17T23:17:39'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# AD09 lista en sldb: qué deja de aceptarse

_Describe the incoming message with enough evidence to triage._

AD09 está en la rama ad09-retire-old-spellings de sldb (4e0aa1a2d) y entra a main cuando cierre task-specir-usa-la-direccion-canonica-de-sldb. Después de eso, sldb://..., st.{...}, se./gse. y docs/<Modelo>/... dejan de aceptarse en normalize_address, resolve_address, edges_from, edges_to, edge_node y el MCP: son un AddressError que dice 'this spelling was retired (AD09); write <canónica>'. Modelo:nombre sigue valiendo (es el export id) y doc:Modelo:nombre sigue siendo un ancla válida. Los recibos viejos se migran con 'deskops desk update --apply' (en specIR son 21, según deskops). Avisen al cerrar su tarea y la integro.
