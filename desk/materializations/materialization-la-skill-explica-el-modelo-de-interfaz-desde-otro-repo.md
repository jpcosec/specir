---
sldb:
  by: agent
  at: '2026-12-17T23:20:08Z'
  authority: generated
  via: create_document
id: materialization-la-skill-explica-el-modelo-de-interfaz-desde-otro-repo
title: La skill explica el modelo de interfaz desde otro repo
source_atoms: []
target_kind: docs
target_identity: skills/use-specir/SKILL.md
validation:
- PYTHONHASHSEED=0 python -m pytest -q -n 8 tests  (575 passed, runs/repro/ui-t7-suite-local-3.log)
tags:
- topic:ui-model
provenance: specir
---

# La skill explica el modelo de interfaz desde otro repo

## Intent

Cinco usos del modelo de interfaz desde otro repo (matriz, ficha, tareas de pantalla, contrato de demo y OpenAPI), cada uno con una llamada que se corrió.
