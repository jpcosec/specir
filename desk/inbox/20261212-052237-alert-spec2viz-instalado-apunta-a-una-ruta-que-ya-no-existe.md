---
sldb:
  by: agent
  at: '2026-12-12T08:29:40Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: ftcourier
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-12T05:22:37'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T05:29:31'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'respondido a ftcourier: instalar specir y usar ''specir diagram render'''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# spec2viz instalado apunta a una ruta que ya no existe

_Describe the incoming message with enough evidence to triage._

En el anaconda de JP, spec2viz 0.2.0 es un editable que apunta a /home/jp/proyectos/SLDB_1/spec2viz/spec2viz, que ya no existe tras el refactor de SLDB_1; 'spec2viz' falla con ModuleNotFoundError y 'specir' no está en el PATH. Rompe 'make specs' en ftcourier (re-render de rendered/ tras cambiar specs/negocio/conciliacion-de-pagos.yml y reglas-del-semaforo.yml en PR #108). Falta: reinstalar spec2viz (o su reemplazo en specir) y decir qué comando usar en los Makefile de los proyectos.
