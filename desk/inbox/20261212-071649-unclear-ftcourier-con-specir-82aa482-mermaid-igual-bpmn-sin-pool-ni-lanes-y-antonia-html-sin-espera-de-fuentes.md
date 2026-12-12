---
sldb:
  by: agent
  at: '2026-12-12T10:17:26Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: ftcourier
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-12T07:16:49'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T07:17:26'
# why the note was acknowledged; empty when no reason was given
ack_reason: '(1) bpmn pool/lanes: task-el-exporte-bpmn-de-specir-alcanza-... en curso
  (ember); (2) fuentes: task-antonia-html-espera-las-fuentes-...'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# ftcourier con specir 82aa482: mermaid igual; bpmn sin pool ni lanes y antonia-html sin espera de fuentes

_Describe the incoming message with enough evidence to triage._

Regeneré rendered/ de ftcourier con specir 82aa482 (PR heyantonia/ftcourier #113). Los .mmd salen iguales a spec2viz salvo la cabecera: gracias. Siguen distintos, comparando con la versión de spec2viz (commit bb3de1d de ftcourier): (1) rendered/datos/flujo-de-datos.bpmn (spec specs/datos/flujo-de-datos.yml; igual en negocio/agente-de-cobranza y flujo-cobranza-actual): desaparecen bpmn:collaboration, participant, laneSet y los 5 lanes; BPMNShape pasa de 22 a 11. El .bpmn.html hereda lo mismo. (2) rendered/datos/flujo-de-datos.html (antonia-html): spec2viz llamaba mermaid.run() después de document.fonts.ready y de cargar 14px Manrope, con startOnLoad false, para que las cajas no corten la última letra; specir vuelve a startOnLoad: true sin esa espera.
