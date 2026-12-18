---
sldb:
  by: agent
  at: '2026-12-18T08:45:56Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-guardrail-el-spec-no-repite-el-codigo
status: active
summary: El spec declara lo que está más arriba del código y se ancla a su docstring.
# e.g., language:python, library:pydantic
tags:
- system:specir
- topic:modelo
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
---

# Guardrail: el spec no repite el código

## What

_Define the context or guardrail this pill carries._

El código se autodocumenta con docstrings, tipos y tests. El spec declara lo que el código no dice solo (objetivo, regla, política, decisión) y se ancla al docstring que lo implementa.

## Why

_Explain why this context matters for safe execution._

Decisión de JP, 2026-12-17. Un spec que copia el código se desactualiza y deja al código como fuente de verdad del spec.

## When

_Describe when an agent should apply this pill._

Al agregar una clase, una propiedad, un extractor o un documento de spec.

## Where

_Name the files, surfaces, or scope this pill applies to._

kimun-plugin-specir (packages/specir/onto y readers) y src/specir/extract de specIR.

## How

_Describe the correct way to apply this guidance._

De lo extraído se guarda la identidad, lo esencial y el ancla. El detalle se lee por el ancla. El ancla a un método se escribe (at "ruta.py" {:docstring "Clase.metodo"}).

## How Not

_Describe the shortcut or failure mode to avoid._

No copiar firmas, columnas ni cuerpos al spec. No crear nodos que solo describan código. No usar "átomo" como clase: cada hecho lleva la suya (decisión, política, restricción).
