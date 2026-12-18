---
sldb:
  by: agent
  at: '2026-12-18T06:04:49Z'
  authority: generated
  via: create_document
id: materialization-migrate-sh-muda-los-atomos-de-deskops-a-kimun
title: migrate.sh muda los átomos de deskops a kimun
source_atoms: []
target_kind: test
target_identity: tests/test_migrate.py
validation:
- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_migrate.py
tags:
- topic:modelo-coherente
provenance: specir
---

# migrate.sh muda los átomos de deskops a kimun

## Intent

migrate.sh declara en kimun cada átomo de conocimiento por su grupo, deja fuera los de proceso y los que la tabla no muda, y no escribe en deskops.
