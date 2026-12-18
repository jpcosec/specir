---
sldb:
  by: agent
  at: '2026-12-18T10:50:02Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-dominio-y-herencia-tiene-sus-formas
title: El aspecto dominio y herencia tiene sus formas en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k domain_and_inheritance
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto dominio y herencia tiene sus formas en kimun

## Intent

test_domain_and_inheritance_aspect: cada forma del dominio y de la herencia tiene un caso que cumple y otro que viola.
