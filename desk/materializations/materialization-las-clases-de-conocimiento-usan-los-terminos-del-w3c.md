---
sldb:
  by: agent
  at: '2026-12-18T06:32:48Z'
  authority: generated
  via: create_document
id: materialization-las-clases-de-conocimiento-usan-los-terminos-del-w3c
title: Las clases de conocimiento y migrate.sh usan los términos del W3C
source_atoms: []
target_kind: test
target_identity: tests/test_migrate.py
validation:
- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_migrate.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Las clases de conocimiento y migrate.sh usan los términos del W3C

## Intent

Term es skos:Concept en un esquema, Guideline es odrl:Policy y el origen de lo mudado es prov:wasDerivedFrom hacia un prov:Entity.
