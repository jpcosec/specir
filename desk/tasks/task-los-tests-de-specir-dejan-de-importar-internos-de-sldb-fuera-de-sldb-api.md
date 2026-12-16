---
sldb:
  by: agent
  at: '2026-12-16T01:17:38Z'
  authority: generated
  via: create_document
id: task-los-tests-de-specir-dejan-de-importar-internos-de-sldb-fuera-de-sldb-api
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

# los tests de specir dejan de importar internos de sldb fuera de sldb api

## Rationale

_Explain why this task exists or the business driver behind it._

Tras la migración a la raíz de sldb.api (ember/sldb-api-root-d, t270 de sldb), las pruebas aún importan internos: sldb.mcp.{extension,server,mutability,context,write,changes}, sldb.code.runtime.available, sldb.ports.kimun_resident.KimunResidentClient y sldb.notations.builtin_palettes. sldb main 164796e6d da: sldb.api.mcp (build_server, serve, ServerContext, Extension, load_extension, discover_extensions, READ/CONTENT/RULES, BatchChange, CreateDocument, Proposal, WriteTools…) y sldb.api.code_runtime_available. Kimun está congelado: el test de KimunResidentClient se salta o sale. builtin_palettes ya no existe (las notaciones son de specIR).

## Goal

_Describe the concrete result this task must produce._

Ningún import de sldb fuera de sldb.api y sldb.api.mcp en src y tests.

## Scope

_State what is in scope and what is out of scope._

tests (y src si aparece algo).

## Implementation Path

_Outline the expected implementation route or affected surface._

Después de que ember/sldb-api-root-d entre a main. Cambiar los imports; test de kimun fuera; lo de builtin_palettes a las paletas de specIR. La guarda test_sldb_api_root_imports también rechaza import sldb.<interno>.

## Validation

_List the checks required before this task can close._

- git grep, guarda y suite completa.

## Done When

_Name the observable condition that makes the task complete._

git grep -nE '(from|import) sldb\.' -- src tests solo da sldb.api y sldb.api.mcp; la guarda lo exige; suite completa verde.
