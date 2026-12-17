---
sldb:
  by: agent
  at: '2026-12-17T18:45:43Z'
  authority: generated
  via: create_document
id: materialization-mc-m0d-install-respeta-la-ruta-declarada
title: mc m0d install respeta la ruta declarada
source_atoms: []
target_kind: test
target_identity: tests/test_install.py
validation:
- python -m pytest -q tests/test_install.py
tags:
- system:specir
---

# mc m0d install respeta la ruta declarada

## Intent

specir install funciona con las dos rutas del modelo de deskops.
