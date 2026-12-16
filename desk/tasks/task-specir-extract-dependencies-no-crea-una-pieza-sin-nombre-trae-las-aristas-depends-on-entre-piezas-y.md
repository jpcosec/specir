---
sldb:
  by: agent
  at: '2026-12-16T01:23:18Z'
  authority: generated
  via: create_document
id: task-specir-extract-dependencies-no-crea-una-pieza-sin-nombre-trae-las-aristas-depends-on-entre-piezas-y
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specir extract dependencies no crea una pieza sin nombre trae las aristas depends on entre piezas y se puede reintentar

## Rationale

_Explain why this task exists or the business driver behind it._

Nota 20261215-213519-unclear-tres-huecos-de-specir-extract-al-pasarlo-por-deskops de deskops: al inventariar deskops con specIR, (1) extract dependencies <repo>/deskops sin --path crea PieceDoc 'piece-' sin title (SLDBValidationError); (2) con --path core,ops,operations,runtime,surfaces,models,testing crea 7 piezas y 0 aristas depends_on aunque surfaces importa operations y operations importa core, ops y runtime; (3) un extract fallido deja documentos registrados y el segundo falla con 'Doc anchor-… already tracked'.

## Goal

_Describe the concrete result this task must produce._

extract dependencies sin --path toma los subpaquetes como piezas (o explica el error) sin crear una pieza vacía; con --path trae las aristas depends_on de los imports entre piezas; un extract que falla no deja documentos a medias (un solo apply_batch o transacción) o un reintento es idempotente.

## Scope

_State what is in scope and what is out of scope._

src/specir/extract y sus tests.

## Implementation Path

_Outline the expected implementation route or affected surface._

Reproducir los tres con un paquete sintético de varios subpaquetes que se importan entre sí (no con deskops). Los imports salen de sldb code_facts (import_sites).

## Validation

_List the checks required before this task can close._

- pytest de tests/extract.

## Done When

_Name the observable condition that makes the task complete._

Tres pruebas sintéticas, una por hueco, que fallan en la base y pasan.
