FILE:desk/tasks/task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado.md
---
sldb:
  by: agent
  at: '2026-12-17T21:16:38Z'
  authority: generated
  via: create_document
id: task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado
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
- src/specir/extract/control_check.py
- tests/extract/test_control_check_playwright.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# un control que no se alcanzo a mirar no queda refutado

## Rationale

_Explain why this task exists or the business driver behind it._

El chequeo con Playwright escribe refutado en el spec cuando la página tarda o el navegador se cae, aunque el control esté. Es evidencia falsa, y es el único fallo que queda de la suite completa (T7).

## Goal

_Describe the concrete result this task must produce._

refutado se escribe solo si se miró la página y el control no está.

## Scope

_State what is in scope and what is out of scope._

La función _found de src/specir/extract/control_check.py y tests/extract/test_control_check_playwright.py. Fuera: subir el timeout_ms de los tests, y cambiar check_controls o los modelos.

## Implementation Path

_Outline the expected implementation route or affected surface._

La reproducción está en runs/repro/ui-t7-control-refutado.log. En _found, wait_for está dentro de un try que convierte cualquier excepción en False. 1. Atrapar solo TimeoutError de playwright.sync_api, importada dentro de la función, porque Playwright es un extra opcional. 2. Si se acaba el tiempo no responder False: seguir a return locator.count() > 0, que mira la página una vez más sin esperar. 3. Cualquier otra excepción, como una página cerrada, se deja subir. check_controls busca todos los controles antes de escribir, así que en ese caso no escribe nada; no hay que cambiarla. 4. Dos tests nuevos en tests/extract/test_control_check_playwright.py, con una página abierta con Chromium sobre el HTML de PAGE: con timeout_ms=0.01, evaluate_page encuentra publish-button y no encuentra ghost; con la página cerrada, evaluate_page lanza una excepción en vez de responder False.

## Validation

_List the checks required before this task can close._

- en robocop2, que tiene Chromium: PYTHONPATH=$PWD/src ../.venv/bin/python -m pytest -q -p no:cacheprovider tests/extract/test_control_check_playwright.py

## Done When

_Name the observable condition that makes the task complete._

Los dos tests nuevos fallan con el código anterior y pasan con el nuevo, y los tres que ya estaban pasan.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

