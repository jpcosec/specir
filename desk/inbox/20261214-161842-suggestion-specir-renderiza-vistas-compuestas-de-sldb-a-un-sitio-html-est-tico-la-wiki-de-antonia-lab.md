---
sldb:
  by: agent
  at: '2026-12-14T19:19:42Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-14T16:18:42'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T16:19:34'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'No es de specIR: specIR no dibuja ni tiene interfaz (docs/decisiones/specir-es-un-plugin-de-sldb.md)
  y su catálogo HTML se retira hacia surface. Reenviado a sldb como exportación de
  una composición/vistas a sitio estático, que también necesita el retiro del catálogo
  de specIR.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir renderiza vistas compuestas de sldb a un sitio HTML estático (la wiki de antonia-lab)

_Describe the incoming message with enough evidence to triage._

antonia-lab necesita publicar su wiki (store docs/diseno/.sldb) como sitio HTML estático regenerable con un comando. Las vistas ya existen: 'sldb views list' en docs/diseno da 'portada' (secciones por tipo: Termino, Axioma, Decision, Servicio, Componente, Entidad, Regla, Recorrido, Paquete, Guia, Pendiente, Ejemplo, Tipo) y una 'pagina-<tipo>' por tipo con param doc* (pagina-servicio y pagina-tipo con secciones VSM S1..S5). Hoy specir solo tiene 'catalog build' (catálogo de diagramas desde vistas.yml o un diagram store) y 'diagram render': ningún comando toma 'sldb views run' y escribe HTML. Pedido: un verbo, por ejemplo 'specir site build --store <dir> --portada portada --out <dir>', que recorra la portada, corra cada pagina-<tipo> con su doc, escriba una página HTML por documento (ficha, cuerpo Markdown, enlaces entre páginas, «qué enlaza aquí» desde edges referrers, índice de búsqueda estático) e incruste los diagramas que la vista ya resuelve (el mapa de anillos sale del store como vista de proyección). Tarea que lo espera: antonia-lab desk/tasks/task-wiki-la-wiki-se-publica-como-sitio-html-legible-desde-sus-vistas-y-se-regenera-con-un-comando.md. Referencia de lo que debe mostrar cada página: plataforma/wiki-ui de antonia-lab (lee los endpoints /views/portada, /document/segments, /render y /edges/referrers de 'sldb serve').
