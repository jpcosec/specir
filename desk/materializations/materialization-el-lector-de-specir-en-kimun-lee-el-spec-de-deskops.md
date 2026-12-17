---
sldb:
  by: agent
  at: '2026-12-17T19:27:16Z'
  authority: generated
  via: create_document
id: materialization-el-lector-de-specir-en-kimun-lee-el-spec-de-deskops
title: El lector de specIR en kimun lee el spec de deskops
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- topic:modelo-coherente
- system:kimun
provenance: specir
---

# El lector de specIR en kimun lee el spec de deskops

## Intent

Un spec guardado en una carpeta spec/ se lee con sus propiedades, la entidad de cada estado y atributo, y solo los contratos citados.
