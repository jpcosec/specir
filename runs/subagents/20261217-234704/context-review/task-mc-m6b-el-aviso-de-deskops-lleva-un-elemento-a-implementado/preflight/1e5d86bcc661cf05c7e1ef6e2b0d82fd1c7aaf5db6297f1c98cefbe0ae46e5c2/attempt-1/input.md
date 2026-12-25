FILE:desk/tasks/task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado.md
---
sldb:
  by: agent
  at: '2026-12-17T23:47:02Z'
  authority: generated
  via: create_document
id: task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6b el aviso de deskops lleva un elemento a implementado

## Rationale

_Explain why this task exists or the business driver behind it._

El contrato del aviso ya está acordado con deskops, que programa su lado. Falta probar que una nota implementa: <id>, atendida con el pill, lleva el elemento a implementado si cumple y lo deja abierto si no cumple.

## Goal

_Describe the concrete result this task must produce._

Una prueba muestra el camino entero, desde la nota de deskops hasta el estado del elemento en kimun.

## Scope

_State what is in scope and what is out of scope._

tests/test_plugin.py de kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR). Fuera: el código de deskops que manda la nota y la guarda SHACL que se le pidió a kimun (nota 20261217-204624 en el inbox de kimun).

## Implementation Path

_Outline the expected implementation route or affected surface._

El procedimiento es el pill pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops. 1. Un test nuevo en tests/test_plugin.py, con _declared_workspace y _commit, que ya existen. Arma un proyecto con dos ApiOperation, op-ok y op-bad, por-implementar y con origen declarado. op-ok tiene implemented-by con ancla al docstring de una función en blog/views.py, y evidenced-by a una Evidence. op-bad no tiene evidencia. 2. Para cada una sigue los pasos 1 a 3 del pill con los comandos de kimun, a través de _ok: kimun declare anchors --since <sha>, kimun doctor y, si los dos dan limpio, verified-at y kimun next <id> --advance --event implement. 3. Comprueba que op-ok queda en implementado y que op-bad queda en por-implementar, con una violación de la forma de AnchorVerified en el doctor. El test no manda notas: la nota es el disparador, y lo que se prueba es lo que viene después.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

El test nuevo pasa: op-ok termina en implementado y op-bad en por-implementar, con la violación que lo explica.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

