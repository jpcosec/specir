---
sldb:
  by: agent
  at: '2026-12-17T23:41:42Z'
  authority: generated
  via: create_document
id: materialization-versiones-y-migraciones-de-un-elemento
title: Versiones y migraciones de un elemento
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Versiones y migraciones de un elemento

## Intent

prov/wasRevisionOf, dcterms/isReplacedBy, retirement-reason, sus formas y el comando specir migrations
