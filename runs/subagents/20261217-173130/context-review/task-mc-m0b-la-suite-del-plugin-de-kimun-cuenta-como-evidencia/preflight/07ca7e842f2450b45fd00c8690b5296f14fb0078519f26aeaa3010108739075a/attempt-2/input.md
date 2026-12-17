FILE:desk/tasks/task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia.md
---
sldb:
  by: agent
  at: '2026-12-17T14:36:23Z'
  authority: generated
  via: save_document_payload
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

Correr desde tests/test_kimun_plugin_suite.py el comando python -m pytest -q tests/test_plugin.py con cwd en ../../kimun-plugins/kimun-plugin-specir, resuelto desde la raíz de specIR, con deskops.testing.foreign_suites.run_foreign_suite(command, cwd=..., env=...). env es os.environ más KIMUN_BIN: el del ambiente o, si no está, ../../kimun/bin/kimun desde la raíz. Si no existe la carpeta del plugin o el archivo de KIMUN_BIN, pytest.skip con la ruta que falta, porque la CI de specIR no tiene ninguno de los dos. Un kimun que existe pero falla hace fallar el test. tests/test_imports.py solo revisa src/specir, así que importar deskops en un test está permitido.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
- PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py

## Done When

_Name the observable condition that makes the task complete._

El test pasa con la suite del plugin sana; falla si se rompe un test del plugin (comprobado a mano, revertido, y la salida guardada en runs/repro/mc-m0b.log); y se salta nombrando la ruta si el plugin no está. Evidencia de cierre: el test, el commit y un MaterializationContractDoc hacia tests/test_kimun_plugin_suite.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

