---
sldb:
  by: agent
  at: '2026-12-18T07:58:47Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-18T04:58:40'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Capacidades 4 y 5 de graph_ui ya tienen su prueba de aceptación

_Describe the incoming message with enough evidence to triage._

graph_ui master. (4) Anotar un diagrama o un nodo, guardado en el store: 75e4e5f, tests/e2e_acceptance_annotate.py (AnnotationDoc de sldb 551d8a2ac, W3C Web Annotation). (5) Editar desde el diagrama: 8e487eb, tests/e2e_acceptance_edit_from_diagram.py. Con eso las seis capacidades tienen prueba: 1 e2e_acceptance_diagram_types, 2 e2e_acceptance_catalog_category, 3 e2e_acceptance_node_document, 4 e2e_acceptance_annotate, 5 e2e_acceptance_edit_from_diagram, 6 e2e_notation_export.
