---
sldb:
  by: agent
  at: '2026-12-18T12:56:17Z'
  authority: generated
  via: create_document
id: materialization-aviso-de-cierre-de-punta-a-punta
title: El aviso de cierre llega de deskops a kimun
source_atoms: []
target_kind: test
target_identity: tests/test_closeout_notice_e2e.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice_e2e.py
tags:
- topic:modelo-coherente
provenance: specir
---

# El aviso de cierre llega de deskops a kimun

## Intent

Cerrar con el deskops real una tarea con spec:<id> deja en kimun verified-at y la evidencia del elemento, pasando por specir closeout-notice.
