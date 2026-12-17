---
sldb:
  by: agent
  at: '2026-12-17T18:04:42Z'
  authority: generated
  via: create_document
id: materialization-mc-m0b-suite-del-plugin-de-kimun
title: mc m0b suite del plugin de kimun
source_atoms: []
target_kind: test
target_identity: tests/test_kimun_plugin_suite.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- system:specir
- topic:pruebas
---

# mc m0b suite del plugin de kimun

## Intent

Corre desde specIR la suite de kimun-plugin-specir para citarla como evidencia de cierre.
