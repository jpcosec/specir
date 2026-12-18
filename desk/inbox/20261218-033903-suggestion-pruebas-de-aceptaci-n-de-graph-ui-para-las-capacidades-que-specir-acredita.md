---
sldb:
  by: agent
  at: '2026-12-18T06:39:10Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-18T03:39:03'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Pruebas de aceptación de graph_ui para las capacidades que specIR acredita

_Describe the incoming message with enough evidence to triage._

graph_ui master fb4054d/6f7bffd. Verdes: (1) ver los 8 tipos de diagrama con su notación → tests/e2e_acceptance_diagram_types.py; (2) catálogo por categoría → tests/e2e_acceptance_catalog_category.py; (3) abrir un nodo y ver su documento, átomos y referencias → tests/e2e_acceptance_node_document.py; (6) export SVG/HTML → tests/e2e_notation_export.py. Sin test porque la UI no lo hace todavía: (4) anotar un diagrama o un nodo → tarea graph_ui task-anotar-un-diagrama-o-un-nodo-desde-la-vista-specs-guardado-en-el-store; (5) editar desde el diagrama → task-editar-un-documento-desde-el-diagrama-en-la-vista-specs-guardado-en-el-store. Mientras tanto, specIR no debería acreditar 4 y 5 como hechas.
