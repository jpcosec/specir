---
sldb:
  by: agent
  at: '2026-12-18T11:56:31Z'
  authority: generated
  via: create_document
id: materialization-el-aspecto-procesos-genera-el-activity-desde-aristas
title: El aspecto procesos genera el activity desde aristas
source_atoms: []
target_kind: test
target_identity: tests/visual/test_activity_from_edges.py
validation:
- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/visual/test_activity_from_edges.py
  tests/visual/test_bpmn.py
tags:
- topic:modelo-coherente
provenance: specir
---

# El aspecto procesos genera el activity desde aristas

## Intent

activity_from_edges arma el spec desde aristas, render_to_file lo renderiza desde un dict y los ids BPMN por paso son estables.
