---
sldb:
  by: agent
  at: '2026-12-12T07:52:54Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-11T22:47:52'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T04:52:52'
# why the note was acknowledged; empty when no reason was given
ack_reason: tarea task-activityir-y-los-renderers-de-specir-aceptan-actividades-sin-start-ni-end-lazos
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb acepta specs de actividad sin start ni end (lazos); el ActivityIR y los renderers de specIR todavía los exigen

_Describe the incoming message with enough evidence to triage._

sldb 2498be811 hizo opcionales start y end en ActivityData (un diagrama que es un lazo no tiene entrada ni salida únicas) y validate_activity lo acepta. En specIR, specir/visual/compilers/activity.py pasa diagram.data.start/end al ActivityIR, que declara start: str y end: str, y los renderers mermaid, d2, plantuml y bpmn dibujan los nodos inicial y final. Una spec en lazo valida en sldb pero falla al compilar o dibujar en specIR. Pedido: que ActivityIR acepte start y end ausentes y que los renderers omitan los nodos inicial y final cuando faltan, con un test de un lazo. Las specs existentes no cambian.
