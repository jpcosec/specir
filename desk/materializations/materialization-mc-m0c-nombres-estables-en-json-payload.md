---
sldb:
  by: agent
  at: '2026-12-17T18:22:53Z'
  authority: generated
  via: create_document
id: materialization-mc-m0c-nombres-estables-en-json-payload
title: mc m0c nombres estables en json payload
source_atoms: []
target_kind: test
target_identity: tests/visual/test_json_payload.py
validation:
- python -m pytest -q tests/visual/test_json_payload.py
tags:
- system:specir
- topic:pruebas
---

# mc m0c nombres estables en json payload

## Intent

El nombre de cada caso no depende del hash del proceso.
