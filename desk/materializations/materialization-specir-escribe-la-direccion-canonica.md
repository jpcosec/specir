---
sldb:
  by: agent
  at: '2026-12-18T04:37:14Z'
  authority: generated
  via: create_document
id: materialization-specir-escribe-la-direccion-canonica
title: specIR escribe la dirección canónica de sldb
source_atoms: []
target_kind: code
target_identity: src/specir/install.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_install.py tests/extract
tags:
- topic:modelo-coherente
provenance: specir
---

# specIR escribe la dirección canónica de sldb

## Intent

Lo que specIR escribe en un store pasa por sldb.api.doc_node_id y sale como st/Modelo/nombre.
