---
sldb:
  by: agent
  at: '2026-12-18T13:29:13Z'
  authority: generated
  via: create_document
id: materialization-lo-extraido-queda-en-kimun-ignorado-por-git
title: Lo extraído queda como declaraciones de kimun ignoradas por git
source_atoms: []
target_kind: test
target_identity: tests/extract/test_to_kimun.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/extract/test_to_kimun.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Lo extraído queda como declaraciones de kimun ignoradas por git

## Intent

specir extract kimun declara lo extraído en kimun/specir/extraido.clj, ignorado por git, con su pasada en PROV, y el veredicto de shapes no cambia.
