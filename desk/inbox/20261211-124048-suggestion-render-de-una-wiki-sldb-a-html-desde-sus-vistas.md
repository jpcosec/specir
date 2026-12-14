---
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-11T12:40:48'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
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
