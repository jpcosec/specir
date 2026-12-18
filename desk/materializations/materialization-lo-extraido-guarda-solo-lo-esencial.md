---
sldb:
  by: agent
  at: '2026-12-18T09:57:06Z'
  authority: generated
  via: create_document
id: materialization-lo-extraido-guarda-solo-lo-esencial
title: Lo extraído del código guarda solo lo esencial de su clase
source_atoms: []
target_kind: test
target_identity: tests/extract/test_essential_fields.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract
tags:
- topic:modelo-coherente
provenance: specir
---

# Lo extraído del código guarda solo lo esencial de su clase

## Intent

Ningún nodo extraído trae un campo fuera de la tabla ESENCIAL; la API trae method y route; ninguna relación trae sitios.
