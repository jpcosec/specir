---
sldb:
  by: agent
  at: '2026-12-16T04:00:36Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-16T00:32:10'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-16T01:00:29'
# why the note was acknowledged; empty when no reason was given
ack_reason: pasó a tarea task-specir-diagram-render-mermaid-escribe-el-mmd-aunque-falte-chrome-y-no-llama-rechazo-a-un-motor-ausen
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir diagram render --renderer mermaid falla sin Chrome y no deja el .mmd

_Describe the incoming message with enough evidence to triage._

Probado el 2026-12-16 con specir main 8f442d3 sobre un spec que generó sldb notations from-graph (7 nodos, 10 aristas). specir diagram render piezas.yml --out out --renderer mermaid sale con 'mermaid engine (mmdc) rejected the diagram: Could not find Chrome (ver. 131...)' y out/ queda vacío. En una máquina sin navegador para puppeteer no hay forma de obtener el texto Mermaid. Esperado: que el .mmd se escriba igual y la validación con el motor sea opcional, o que un error del motor por falta de navegador no se informe como diagrama rechazado.
