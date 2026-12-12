---
sldb:
  by: agent
  at: '2026-12-12T21:45:22Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-09T17:36:26'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T18:45:21'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Triaje 2026-12-12: los fallos de render de state pasan a la tarea ''los
  exportes de un diagrama state no fallan en json...''; el modelo (paralelas, final
  con resultado, historia, entry/exit, x-*, refs) es de sldb y va en nota a su inbox;
  los exportadores SCXML/python-statemachine quedan en el drawer de specIR esperando
  ese modelo.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# state: región paralela y resultado de estado final (de AntonIA, vía spec2viz)

_Describe the incoming message with enough evidence to triage._

Reenviada desde el desk de spec2viz en robocop2 (nota 20261204-033646, nunca subida; spec2viz se retira el 2026-12-09). Remitente original: AntonIA (F1.5). Proyectan las máquinas de estado de docs/diseno/ejemplos a specs type=state. Dos cosas no tienen representación: (1) las regiones paralelas de un estado compuesto (sistema-programa: estado atender con subestados seguridad y acompanamiento en paralelo); hoy se anidan con contains y se pierde el paralelismo. (2) el resultado de un estado final (listo/cumplido, abandonado, derivado), que hoy va pegado a la etiqueta porque StateModel no tiene campo de resultado. Pedido: soportar región paralela y resultado por estado final en el modelo state, o indicar la forma canónica. Sin bloqueo. Se suma al punto 1 de la nota 20261202-020219 de Chatbot_Infra (statecharts completos).
