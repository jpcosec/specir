---
sldb:
  by: agent
  at: '2026-12-18T12:07:43Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-estilo-y-componentes-tiene-sus-formas
title: El aspecto estilo y componentes tiene sus formas en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k style_and_components
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto estilo y componentes tiene sus formas en kimun

## Intent

test_style_and_components_aspect: los tokens están en su esquema, cada valor de skin es completo, los componentes se estilan con tokens y se usan; cada forma con un caso que cumple y otro que viola.
