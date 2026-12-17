---
sldb:
  by: agent
  at: '2026-12-17T20:16:57Z'
  authority: generated
  via: create_document
id: materialization-specir-about-informa-el-store-que-encuentra-o-que-no-hay
title: specir about informa el store que encuentra o que no hay
source_atoms: []
target_kind: test
target_identity: tests/visual/test_cli.py
validation:
- python -m pytest -q tests/visual/test_cli.py
tags:
- topic:ui-model
provenance: specir
---

# specir about informa el store que encuentra o que no hay

## Intent

El comando about dice qué store hay por encima de la carpeta, haya o no uno.
