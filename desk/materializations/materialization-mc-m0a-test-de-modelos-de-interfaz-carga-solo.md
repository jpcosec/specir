---
sldb:
  by: agent
  at: '2026-12-17T18:04:31Z'
  authority: generated
  via: create_document
id: materialization-mc-m0a-test-de-modelos-de-interfaz-carga-solo
title: mc m0a test de modelos de interfaz carga solo
source_atoms: []
target_kind: test
target_identity: tests/ux/test_interface_models.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/ux/test_interface_models.py
tags:
- system:specir
- topic:pruebas
---

# mc m0a test de modelos de interfaz carga solo

## Intent

El test agrega tests/extract a sys.path y corre sin otro test antes.
