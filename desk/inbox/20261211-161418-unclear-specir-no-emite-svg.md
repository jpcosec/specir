---
sldb:
  by: agent
  at: '2026-12-14T23:31:51Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-11T16:14:18'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T20:31:35'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Resuelta: specIR no dibuja (docs/decisiones/specir-es-un-plugin-de-sldb.md);
  el SVG sale del modo lector de graph_ui, notation-export.mjs --format svg (graph_ui
  864cc13), y specir diagram render --renderer reader-html da un HTML autocontenido
  sin red.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir no emite SVG

_Describe the incoming message with enough evidence to triage._

specir diagram render no produce SVG: --renderer d2 escribe .d2 (sin binario d2 en la máquina) y mermaid escribe .mmd; hubo que pasar por mmdc. Pedido genérico: una salida SVG directa (o documentar el paso). Además el .mmd generado lleva en un comentario la ruta absoluta del spec de entrada.
