---
sldb:
  by: agent
  at: '2026-12-18T12:11:09Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-linting-tiene-sus-formas
title: El aspecto linting tiene sus formas en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k linting
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto linting tiene sus formas en kimun

## Intent

test_linting_aspect: una regla de linter tiene código, la corre un linter y respalda una restricción; cada forma con un caso que cumple y otro que viola.
