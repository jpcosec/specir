FILE:desk/tasks/task-mc-m0c-los-tests-se-juntan-en-el-mismo-orden-en-cada-proceso.md
---
sldb:
  by: agent
  at: '2026-12-17T18:21:27Z'
  authority: generated
  via: save_document_payload
id: task-mc-m0c-los-tests-se-juntan-en-el-mismo-orden-en-cada-proceso
status: draft
summary: ''
tags:
- topic:modelo-coherente
- topic:pruebas
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/visual/test_json_payload.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0c los tests se juntan en el mismo orden en cada proceso

## Rationale

_Explain why this task exists or the business driver behind it._

La suite con pytest -n 4 no arranca en robocop2: pytest-xdist exige que todos los procesos junten los mismos tests con el mismo nombre.

## Goal

_Describe the concrete result this task must produce._

pytest --collect-only da los mismos nombres de test con cualquier PYTHONHASHSEED.

## Scope

_State what is in scope and what is out of scope._

Solo tests/visual/test_json_payload.py. Fuera: lo que el test comprueba, src/ y desk/config.json.

## Implementation Path

_Outline the expected implementation route or affected surface._

Causa, ya comprobada: el decorador parametrize de test_json_payload_keys_per_diagram_type tiene ids=lambda value: getattr(value, "__name__", str(value)). Para la clase del diagrama da su nombre, pero el otro valor es una tupla (ruta, conjunto de claves) y str() la imprime entera: el orden de un conjunto cambia con el hash de cada proceso, y con él el nombre del test. Es el único test con ese problema: se comparó la lista completa con PYTHONHASHSEED 1 y 2. Pasos: 1. La reproducción ya está en runs/repro/mc-m0c.log (salida de robocop2). 2. Cambiar ese ids por lambda value: value[0].name if isinstance(value, tuple) else value.__name__, para que la tupla use solo el nombre de su archivo. No cambiar CASES ni el cuerpo del test. 3. Correr la Validation: diff no debe imprimir nada.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=1 python -m pytest --collect-only -q tests/visual/test_json_payload.py > /tmp/c1; PYTHONHASHSEED=2 python -m pytest --collect-only -q tests/visual/test_json_payload.py > /tmp/c2; diff <(grep :: /tmp/c1) <(grep :: /tmp/c2)
- python -m pytest -q tests/visual/test_json_payload.py

## Done When

_Name the observable condition that makes the task complete._

diff no imprime nada y el archivo de test pasa.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0c-los-tests-se-juntan-en-el-mismo-orden-en-cada-proceso: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

