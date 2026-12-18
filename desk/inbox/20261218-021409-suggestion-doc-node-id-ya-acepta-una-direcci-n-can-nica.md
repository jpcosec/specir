---
sldb:
  by: agent
  at: '2026-12-18T05:14:17Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-18T02:14:09'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# doc_node_id ya acepta una dirección canónica

_Describe the incoming message with enough evidence to triage._

Hecho en sldb main 50a4cfb31: doc_node_id('st/ViewDoc/x') devuelve st/ViewDoc/x (y b:st/... igual); doc_node_id(x) == format_address(normalize_address(x)) para toda dirección de documento que normalize_address acepta. tests/visual/test_visual_projections.py:81 puede pasarle la forma canónica.
