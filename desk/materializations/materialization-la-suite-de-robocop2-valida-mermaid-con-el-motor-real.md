---
sldb:
  by: agent
  at: '2026-12-17T20:18:35Z'
  authority: generated
  via: save_document_payload
id: materialization-la-suite-de-robocop2-valida-mermaid-con-el-motor-real
title: La suite de robocop2 valida mermaid con el motor real
source_atoms: []
target_kind: config
target_identity: desk/config.json
validation:
- python -m pytest -q tests/visual/test_renderers.py
tags:
- topic:ui-model
provenance: specir
---

# La suite de robocop2 valida mermaid con el motor real

## Intent

El comando de la suite declara dónde está mmdc.
