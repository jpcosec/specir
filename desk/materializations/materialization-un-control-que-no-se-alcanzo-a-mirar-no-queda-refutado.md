---
sldb:
  by: agent
  at: '2026-12-17T21:21:08Z'
  authority: generated
  via: create_document
id: materialization-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado
title: Un control que no se alcanzó a mirar no queda refutado
source_atoms: []
target_kind: source_file
target_identity: src/specir/extract/control_check.py
validation:
- python -m pytest -q tests/extract/test_control_check_playwright.py
tags:
- topic:ui-model
provenance: specir
---

# Un control que no se alcanzó a mirar no queda refutado

## Intent

El chequeo con Playwright escribe refutado solo si miró la página y el control no está.
