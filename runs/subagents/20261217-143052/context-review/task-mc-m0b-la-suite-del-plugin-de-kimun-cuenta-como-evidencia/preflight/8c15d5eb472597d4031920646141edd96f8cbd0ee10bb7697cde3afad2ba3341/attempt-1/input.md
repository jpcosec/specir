FILE:desk/tasks/task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia.md
---
sldb:
  by: agent
  at: '2026-12-17T14:25:18Z'
  authority: generated
  via: create_document
id: task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- tests/test_imports.py
depends_on: []
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/test_kimun_plugin_suite.py
pointers: []
task_type: task.code
phase: mc-f0
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0b la suite del plugin de kimun cuenta como evidencia

## Rationale

_Explain why this task exists or the business driver behind it._

El cierre de una tarea de código solo acepta como evidencia un test .py dentro de tests/ de este repo, y el plugin vive en otro. Sin un puente, ninguna tarea de M1 se puede cerrar.

## Goal

_Describe the concrete result this task must produce._

Un test de specIR corre la suite de kimun-plugin-specir y falla si ella falla.

## Scope

_State what is in scope and what is out of scope._

Un archivo nuevo, tests/test_kimun_plugin_suite.py. Fuera: cambiar la suite del plugin y cambiar deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._

Usar deskops.testing.foreign_suites.run_foreign_suite(command, cwd=...) con el comando python -m pytest -q tests/test_plugin.py y cwd en ../../kimun-plugins/kimun-plugin-specir, resuelto desde la raíz de este repo. KIMUN_BIN se toma del ambiente y, si no está, es ../../kimun/bin/kimun desde la raíz de este repo. Si falta el checkout del plugin o ese kimun, el test se salta diciendo cuál falta: la CI de specIR no tiene ninguno de los dos. tests/test_imports.py dice qué puede importar el repo; si rechaza deskops en un test, correr el mismo comando con subprocess.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
- PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py

## Done When

_Name the observable condition that makes the task complete._

El test pasa con la suite del plugin sana; falla si se rompe a propósito un test del plugin (se comprueba a mano y se revierte); y se salta, con el motivo, si el plugin no está.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

