---
sldb:
  by: agent
  at: '2026-12-18T08:00:54Z'
  authority: generated
  via: create_document
id: materialization-migrate-sh-declara-el-spec-con-el-mismo-veredicto
title: migrate.sh declara el spec y kimun da el mismo veredicto
source_atoms: []
target_kind: test
target_identity: tests/test_migrate.py
validation:
- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_migrate.py
tags:
- topic:modelo-coherente
provenance: specir
---

# migrate.sh declara el spec y kimun da el mismo veredicto

## Intent

migrate.sh --spec declara lo que los readers leen del store y los hallazgos de shapes son iguales con el store y con solo lo declarado.
