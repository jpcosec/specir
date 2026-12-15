---
sldb:
  by: agent
  at: '2026-12-15T07:31:26Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-15T00:11:12'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T04:31:07'
# why the note was acknowledged; empty when no reason was given
ack_reason: Paso a tarea task-el-renderizador-de-componentes-respeta-style-kinds-font-en-mermaid-y-da-un-puml-que-plantuml-acepta.
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Renderizador de componentes: (1) mermaid ignora style.kinds.*.font y esc

_Describe the incoming message with enough evidence to triage._

Renderizador de componentes: (1) mermaid ignora style.kinds.*.font y escribe color:#e6edf3 fijo (texto blanco sobre relleno claro); (2) --renderer plantuml genera un .puml que PlantUML 1.2026.2 rechaza en la línea 4 (component dentro de package con etiqueta larga con dos puntos y comas). Spec que lo reproduce: heyantonia/mepu rama rediseno/motor, specs/modelo/componentes.yml (15-12).
