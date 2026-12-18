---
sldb:
  by: agent
  at: '2026-12-18T12:31:42Z'
  authority: generated
  via: create_document
id: materialization-cada-aspecto-de-m4-tiene-un-caso-del-blog
title: Cada aspecto de M4 tiene un caso del blog que cumple y otro que viola
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k each_aspect_over_the_blog
tags:
- topic:modelo-coherente
provenance: specir
---

# Cada aspecto de M4 tiene un caso del blog que cumple y otro que viola

## Intent

test_each_aspect_over_the_blog: sobre el store del blog, el veredicto de shapes da exactamente un hallazgo por aspecto en el caso que viola y ninguno en los que cumplen.
