---
sldb:
  by: agent
  at: '2026-12-18T11:08:10Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-arquitectura-tiene-sus-formas
title: El aspecto arquitectura tiene sus formas en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k architecture
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto arquitectura tiene sus formas en kimun

## Intent

test_architecture_aspect: ninguna pieza depende de una deprecada; depends-on y activates llegan a piezas; cada forma con un caso que cumple y otro que viola.
