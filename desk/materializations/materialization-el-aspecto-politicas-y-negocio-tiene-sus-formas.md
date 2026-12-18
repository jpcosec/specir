---
sldb:
  by: agent
  at: '2026-12-18T11:35:31Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-politicas-y-negocio-tiene-sus-formas
title: El aspecto políticas y negocio tiene sus formas en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k policies_and_business
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto políticas y negocio tiene sus formas en kimun

## Intent

test_policies_and_business_aspect: una guía tiene reglas ODRL y cada regla nombra su acción y su objeto; cada forma con un caso que cumple y otro que viola.
