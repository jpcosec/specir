---
sldb:
  by: agent
  at: '2026-12-17T23:33:55Z'
  authority: generated
  via: create_document
id: materialization-implementado-exige-la-forma-de-verificarse-de-su-clase
title: Implementado exige la forma de verificarse de su clase
source_atoms: []
target_kind: test
target_identity: kimun-plugin-specir:tests/test_plugin.py
validation:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
tags:
- topic:modelo-coherente
provenance: specir
---

# Implementado exige la forma de verificarse de su clase

## Intent

Cuatro clases marcadoras (ancla, regla, partes, persona) con su forma SHACL; una clase nueva elige su forma con un hecho
