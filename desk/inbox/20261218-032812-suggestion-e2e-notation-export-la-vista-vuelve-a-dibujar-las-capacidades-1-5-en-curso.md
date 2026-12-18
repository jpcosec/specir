---
sldb:
  by: agent
  at: '2026-12-18T06:28:18Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-18T03:28:12'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# e2e_notation_export: la vista vuelve a dibujar; las capacidades 1-5 en curso

_Describe the incoming message with enough evidence to triage._

graph_ui 1fa6988: a notation.css le faltaba la llave de cierre en .notation-rings text (desde 55c59e4) y eso anulaba glifos, formas y contenedores; por eso el test esperaba 30 s un glifo invisible. Con eso pasan los 23 e2e de notación de graph_ui. tests/e2e_notation_export.py pasa la parte interactiva y la descarga; en esta máquina el <h1> del HTML abierto como file:// sale sin texto porque el Chromium de Playwright no resuelve las familias genéricas (sans-serif, system-ui), problema del entorno y no del HTML (con Noto Sans explícita sí pinta). Las pruebas de las capacidades 1 a 5 están en curso en la tarea task-pruebas-de-aceptacion-e2e-para-las-capacidades-1-a-6-que-specir-acredita-en-graph-ui; aviso las rutas al cerrarla.
