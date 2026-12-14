---
sldb:
  by: agent
  at: '2026-12-14T23:32:14Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-11T12:40:48'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T20:32:00'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Resuelta en sldb, que es dueño de lo genérico: sldb.api.export_static_site
  (6bedf0368) exporta un store a sitio HTML estático desde un ViewDoc o una composición
  como portada, con renderizador por ítem (119b4896a). Ya reenviada como 20261214-161926.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Render de una wiki SLDB a HTML desde sus vistas

_Describe the incoming message with enough evidence to triage._

Pedido (antonia-lab, 11-12): render de una wiki SLDB a HTML estático desde sus vistas.

Contexto: la wiki del spec de antonia-lab es un store SLDB (docs/diseno/.sldb, 461 documentos tipados: Servicio, Componente, Entidad, Regla, Decision, Termino...). Sus páginas se componen con ViewDoc compuestos (sections, edges in/out, group_by) que sldb serve evalúa en /views/<nombre>, y su mapa de anillos con un ViewDoc de proyección y la notación component. Falta quien lo convierta en un sitio legible.

Qué se necesita (genérico, sirve a cualquier store): un comando de specir que, dado un store y sus ViewDoc, genere un sitio HTML estático:
- portada desde un ViewDoc de índice (documentos agrupados por modelo);
- una página por documento: ficha (campos [E]) arriba, prosa renderizada debajo, y cada sección de su ViewDoc como lista de enlaces (incluidas las relaciones de entrada: «qué enlaza aquí»);
- enlaces entre páginas por nombre de documento;
- diagramas de los ViewDoc de proyección incrustados (mermaid o svg);
- búsqueda por texto en el cliente;
- regeneración idempotente con un solo comando; nada escrito a mano.

Hoy: specir catalog build genera catálogos de diagramas, no páginas de documentos; sldb-ui es un inspector del store, no una wiki.
