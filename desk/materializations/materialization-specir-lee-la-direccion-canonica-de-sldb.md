---
sldb:
  by: agent
  at: '2026-12-18T02:18:46Z'
  authority: generated
  via: create_document
id: materialization-specir-lee-la-direccion-canonica-de-sldb
title: specIR lee la dirección canónica de sldb
source_atoms: []
target_kind: code
target_identity: src/specir/impact.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_mcp_extension.py tests/ux
tags:
- topic:modelo-coherente
provenance: specir
---

# specIR lee la dirección canónica de sldb

## Intent

impact, mcp_extension, ux y projections leen [store:]st/Modelo/nombre igual que Modelo:nombre, con normalize_address de sldb.
