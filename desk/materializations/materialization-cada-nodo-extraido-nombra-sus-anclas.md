---
sldb:
  by: agent
  at: '2026-12-18T10:40:37Z'
  authority: generated
  via: create_document
id: materialization-cada-nodo-extraido-nombra-sus-anclas
title: Cada nodo extraído nombra sus anclas en su propio campo
source_atoms: []
target_kind: test
target_identity: tests/extract/test_essential_fields.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_impact_reaches_work_documents.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Cada nodo extraído nombra sus anclas en su propio campo

## Intent

Todo nodo extraído con hechos trae anchors y no trae description; impact lee las anclas de ese campo.
