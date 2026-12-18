---
sldb:
  by: agent
  at: '2026-12-18T11:34:16Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-datos-y-etl-tiene-sus-formas
title: El aspecto datos y ETL tiene sus formas en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_plugin.py -k data_and_etl
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto datos y ETL tiene sus formas en kimun

## Intent

test_data_and_etl_aspect: un DataJob lee y produce tablas (PROV) y una operación escribe una entidad o una tabla; cada forma con un caso que cumple y otro que viola.
