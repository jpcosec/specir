---
sldb:
  by: agent
  at: '2026-12-18T06:46:08Z'
  authority: generated
  via: create_document
id: materialization-la-capacidad-6-cita-su-prueba-de-graph-ui
title: La capacidad 6 cita su prueba de aceptación de graph_ui
source_atoms: []
target_kind: test
target_identity: graph_ui:tests/e2e_notation_export.py
validation:
- cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_notation_export.py
tags:
- topic:capacidades
provenance: specir
---

# La capacidad 6 cita su prueba de aceptación de graph_ui

## Intent

deskops doctor deja de marcar la capacidad 6 en rule-specir-capability-has-an-acceptance-test, porque su accepted_by apunta a una prueba verde de graph_ui.
