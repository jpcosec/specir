---
sldb:
  by: agent
  at: '2026-12-18T07:05:49Z'
  authority: generated
  via: create_document
id: materialization-los-atomos-de-specir-se-mudan-con-migrate-sh
title: Los átomos de specIR tienen grupo y se mudan con migrate.sh
source_atoms: []
target_kind: test
target_identity: tests/test_migrate.py
validation:
- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_migrate.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Los átomos de specIR tienen grupo y se mudan con migrate.sh

## Intent

migrate.sh muda átomos de cualquier checkout con --origen, el nodo de origen lleva ese prefijo y un id repetido no se pisa.
