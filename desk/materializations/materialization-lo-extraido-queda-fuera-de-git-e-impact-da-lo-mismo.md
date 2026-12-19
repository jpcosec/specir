---
sldb:
  by: agent
  at: '2026-12-19T04:15:35Z'
  authority: generated
  via: create_document
id: materialization-lo-extraido-queda-fuera-de-git-e-impact-da-lo-mismo
title: Lo extraído queda fuera de git e impact da lo mismo
source_atoms: []
target_kind: test
target_identity: tests/extract/test_extracted_is_ignored.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_impact_reaches_work_documents.py
  tests/test_extract_python_cli.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Lo extraído queda fuera de git e impact da lo mismo

## Intent

La extracción deja specir/extracted/ y specir/anchors/ en el .gitignore del proyecto analizado, e impact da el mismo resultado con ellos ignorados y sin el respaldo por description.
