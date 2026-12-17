---
sldb:
  by: agent
  at: '2026-12-17T23:33:24Z'
  authority: generated
  via: create_document
id: materialization-un-elemento-se-ancla-al-docstring-que-lo-implementa
title: Un elemento se ancla al docstring que lo implementa
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Un elemento se ancla al docstring que lo implementa

## Intent

implemented-by y verified-at; la comparación es kimun declare anchors --since
