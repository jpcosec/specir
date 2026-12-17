FILE:desk/tasks/task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios.md
---
sldb:
  by: agent
  at: '2026-12-17T14:25:59Z'
  authority: generated
  via: create_document
id: task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/README.md
depends_on:
- task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea
- task-mc-m1c-el-estado-de-un-elemento-del-spec
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files: []
pointers: []
task_type: task.code
phase: mc-f2
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1d evidencia y desconocidos como elementos propios

## Rationale

_Explain why this task exists or the business driver behind it._

Hoy la evidencia de un hecho es un campo de texto y lo que no se sabe es otro. Así no se puede citar una evidencia desde dos hechos ni cerrar un desconocido.

## Goal

_Describe the concrete result this task must produce._

La evidencia y lo que no se sabe son elementos del grafo, con identidad.

## Scope

_State what is in scope and what is out of scope._

packages/specir/onto, packages/specir/views y tests del plugin. Fuera: depender de REA y migrar los campos de texto existentes.

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer docs/modelo/rea.md (M1a): define qué campos se toman. Evidence y Unknown son clases bajo prov/Entity. Un elemento cita su evidencia con una relación propia, y una evidencia dice de cuál nace con prov/wasDerivedFrom. Un Unknown dice sobre qué elemento es y está abierto o resuelto; resuelto exige citar una evidencia. Una vista lista los abiertos. Las formas siguen el patrón de las que ya hay en onto.clj.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, la vista lista un desconocido abierto y deja de listarlo al resolverlo con evidencia; resolverlo sin evidencia sale como violación. Al cerrar: commit en el plugin citado como kimun-plugin-specir:<sha>, tests/test_kimun_plugin_suite.py como evidencia de tests y una materialización hacia el archivo de test del plugin.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

