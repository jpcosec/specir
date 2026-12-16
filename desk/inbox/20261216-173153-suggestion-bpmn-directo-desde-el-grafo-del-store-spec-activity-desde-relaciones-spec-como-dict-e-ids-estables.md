---
sldb:
  by: agent
  at: '2026-12-16T20:32:08Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-16T17:31:53'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# BPMN directo desde el grafo del store: spec activity desde relaciones, spec como dict e ids estables

_Describe the incoming message with enough evidence to triage._

deskops (b58330195, deskops2/operations/flujo.py) muestra el ciclo de vida del desk como BPMN con specir.visual.render_to_file(spec.yml, out, renderer='bpmn'). Hoy deskops traduce a mano los documentos de desk/lifecycle (RitualDoc y sus aristas con relation_type, condición y terminal) a un spec activity, porque 'sldb notations from-graph' solo genera specs component. Pedidos: (1) generar un spec activity desde el grafo del store dado un modelo de nodo y un tipo de relación: una rama por arista, etiqueta 'relation_type [condición]', aristas terminales como pasos finales; (2) que render_to_file o la API acepten el spec como dict, sin YAML temporal; (3) un id de elemento BPMN estable y documentado por paso (hoy deskops depende de la convención interna Task_<id>). Con (1) deskops borra su _spec().
