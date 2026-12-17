---
sldb:
  by: agent
  at: '2026-12-17T23:30:03Z'
  authority: generated
  via: create_document
id: materialization-el-estado-de-un-elemento-del-spec
title: El estado de un elemento del spec
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- topic:modelo-coherente
provenance: specir
---

# El estado de un elemento del spec

## Intent

spec-status con su máquina SCXML, y las formas que lo exigen
