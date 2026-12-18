---
sldb:
  by: agent
  at: '2026-12-18T06:43:07Z'
  authority: generated
  via: create_document
id: materialization-capacidad-6-incrustar-un-diagrama-como-svg-o-html
title: capacidad-6-incrustar-un-diagrama-como-svg-o-html graph_ui:tests/e2e_notation_export.py
source_atoms:
- CapabilityDoc:capacidad-6-incrustar-un-diagrama-como-svg-o-html
target_kind: test
target_identity: graph_ui:tests/e2e_notation_export.py
validation:
- cd /home/jp/proyectos/SLDB_1/UIs/graph_ui && python -m pytest -q tests/e2e_notation_export.py
tags:
- system:ir
- topic:capacidades
---

# capacidad-6-incrustar-un-diagrama-como-svg-o-html graph_ui:tests/e2e_notation_export.py

## Intent

La prueba de aceptación de la capacidad 6 es tests/e2e_notation_export.py de graph_ui: de un spec sale un .svg y un .html autocontenido que se abren sin servidor.
