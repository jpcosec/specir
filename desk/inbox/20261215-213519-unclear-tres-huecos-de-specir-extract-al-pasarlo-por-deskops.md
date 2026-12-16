---
sldb:
  by: agent
  at: '2026-12-16T01:23:32Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-15T21:35:19'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T22:23:27'
# why the note was acknowledged; empty when no reason was given
ack_reason: pasó a tarea task-specir-extract-dependencies-no-crea-una-pieza-sin-nombre-trae-las-aristas-depends-on-entre-piezas-y
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Tres huecos de specir extract al pasarlo por deskops

_Describe the incoming message with enough evidence to triage._

Al inventariar deskops con specIR (store aparte en /tmp, specir-install y luego extract), aparecieron tres huecos:

1. specir extract dependencies <repo>/deskops sin --path falla: crea una PieceDoc 'piece-' sin title (SLDBValidationError: PieceDoc title Field required). Parece que toma la raíz del paquete como una pieza de nombre vacío.
2. Con --path core --path ops --path operations --path runtime --path surfaces --path models --path testing crea las 7 piezas, pero ninguna arista depends_on entre ellas (sldb graph get PieceDoc:piece-surfaces no trae ninguna), aunque surfaces importa operations, y operations importa core, ops y runtime. sldb notations from-graph --model PieceDoc da 7 nodos y 0 aristas.
3. Un primer intento fallido deja documentos registrados: el segundo extract falla con 'Doc anchor-… already tracked'. Hay que borrar el store para reintentar.

Lo que funcionó bien: python-cli encontró los 102 modelos de dominio, y el desconocido del CLI armado desde una tabla está bien explicado.

El resultado quedó en deskops docs/reconstruccion/ (d060b3b7b).
