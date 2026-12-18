---
sldb:
  by: agent
  at: '2026-12-18T12:45:29Z'
  authority: generated
  via: create_document
id: materialization-specir-comprueba-el-aviso-de-cierre
title: specIR comprueba el aviso de cierre y declara la verificación en kimun
source_atoms: []
target_kind: test
target_identity: tests/test_closeout_notice.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice.py
tags:
- topic:modelo-coherente
provenance: specir
---

# specIR comprueba el aviso de cierre y declara la verificación en kimun

## Intent

specir closeout-notice comprueba commit y tests del aviso de cierre y declara en kimun verified-at y la evidencia del elemento, o rechaza con motivo.
