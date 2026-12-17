---
sldb:
  by: agent
  at: '2026-12-17T21:21:33Z'
  authority: generated
  via: create_document
id: materialization-los-tests-del-chequeo-de-controles-distinguen-ausente-de-no-mirado
title: Los tests del chequeo de controles distinguen ausente de no mirado
source_atoms: []
target_kind: test
target_identity: tests/extract/test_control_check_playwright.py
validation:
- python -m pytest -q tests/extract/test_control_check_playwright.py
tags:
- topic:ui-model
provenance: specir
---

# Los tests del chequeo de controles distinguen ausente de no mirado

## Intent

Quedarse sin tiempo no refuta un control que está, y una página cerrada lanza un error en vez de refutar.
