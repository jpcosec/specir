---
# unclear | suggestion
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-11T16:14:18'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir no emite SVG

_Describe the incoming message with enough evidence to triage._

specir diagram render no produce SVG: --renderer d2 escribe .d2 (sin binario d2 en la máquina) y mermaid escribe .mmd; hubo que pasar por mmdc. Pedido genérico: una salida SVG directa (o documentar el paso). Además el .mmd generado lleva en un comentario la ruta absoluta del spec de entrada.
