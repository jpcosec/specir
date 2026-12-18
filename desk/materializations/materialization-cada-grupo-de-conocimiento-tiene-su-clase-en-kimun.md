---
sldb:
  by: agent
  at: '2026-12-18T05:34:38Z'
  authority: generated
  via: create_document
id: materialization-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun
title: Cada grupo de conocimiento tiene su clase en kimun
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Cada grupo de conocimiento tiene su clase en kimun

## Intent

test_each_knowledge_group_has_its_class: Decision, Guideline, Term y Constraint, cada una con su forma de verificarse.
