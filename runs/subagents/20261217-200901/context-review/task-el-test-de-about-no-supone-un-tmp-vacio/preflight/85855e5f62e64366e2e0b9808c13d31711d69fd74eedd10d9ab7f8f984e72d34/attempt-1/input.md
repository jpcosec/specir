FILE:desk/tasks/task-el-test-de-about-no-supone-un-tmp-vacio.md
---
sldb:
  by: agent
  at: '2026-12-17T20:08:38Z'
  authority: generated
  via: create_document
id: task-el-test-de-about-no-supone-un-tmp-vacio
status: draft
summary: ''
tags:
- topic:ui-model
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- tests/visual/test_cli.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# el test de about no supone un tmp vacio

## Rationale

_Explain why this task exists or the business driver behind it._

El fallo que queda de la suite completa (T7): test_about_names_the_commands_of_specir_and_sldb supone que no hay un store de sldb sobre su carpeta temporal, y en robocop2 otro programa dejó uno en /tmp/.sldb.

## Goal

_Describe the concrete result this task must produce._

El test pasa haya o no un store por encima de su carpeta temporal.

## Scope

_State what is in scope and what is out of scope._

tests/visual/test_cli.py. Fuera: borrar el store de /tmp, que no es de specIR, y cambiar el comando about, que informa bien lo que encuentra.

## Implementation Path

_Outline the expected implementation route or affected surface._

La salida está en runs/repro/ui-t7-store-en-tmp.log. En test_about_names_the_commands_of_specir_and_sldb, reemplazar la línea assert f"no .sldb store above {tmp_path}" in r.output por: store = find_spec_store(tmp_path), importada de sldb.api dentro del test como hace about en src/specir/cli.py; y assert (str(store) if store else f"no .sldb store above {tmp_path}") in r.output. El resto del test no cambia. Para probar el caso con store: crear una carpeta vacía, inicializarle un store con sldb stores init --path CARPETA y correr el test con --basetemp CARPETA/pt.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/visual/test_cli.py -k about
- el mismo comando con --basetemp dentro de una carpeta que tiene un store

## Done When

_Name the observable condition that makes the task complete._

El test pasa en los dos casos: sin store por encima y con uno.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-el-test-de-about-no-supone-un-tmp-vacio: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

