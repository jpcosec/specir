FILE:desk/tasks/task-mc-m1c-el-estado-de-un-elemento-del-spec.md
---
sldb:
  by: agent
  at: '2026-12-17T14:25:48Z'
  authority: generated
  via: create_document
id: task-mc-m1c-el-estado-de-un-elemento-del-spec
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
- docs/modelo/deskops.md
depends_on:
- task-mc-m0-cerrar-lo-abierto
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files: []
pointers: []
task_type: task.code
phase: mc-f1
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1c el estado de un elemento del spec

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: el spec se declara antes que el código, en estado por implementar, y pasa a implementado cuando se comprueba.

## Goal

_Describe the concrete result this task must produce._

Un elemento del spec tiene un estado, y kimun sabe qué transiciones admite.

## Scope

_State what is in scope and what is out of scope._

packages/specir/onto y tests del plugin. Fuera: qué exige cada transición (M1f), anclas (M1e) y versiones (M1g). No se agregan campos a los modelos de Python.

## Implementation Path

_Outline the expected implementation route or affected surface._

Tomar como modelo kimun/desk.clj de kimun: la relación desk/status y el esquema SKOS desk/TaskStatus. Declarar en specir/onto la relación spec-status, un skos/ConceptScheme SpecStatus con tres conceptos (por-implementar, implementado, retirado) y una máquina SCXML ligada con sh/targetClass SpecElement y sh/path spec-status. Transiciones: por-implementar a implementado (evento implement), implementado a por-implementar (evento reopen), y cualquiera de las dos a retirado (evento retire), que es final. Una forma exige a lo más un estado, tomado del esquema. El estado se declara en los archivos .clj del proyecto sobre el mismo término que usa el lector de sldb, no en el documento de sldb. Un elemento extraído del código no necesita estado.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, kimun next sobre un elemento por implementar muestra el evento implement, --advance lo lleva a implementado, y un estado fuera del esquema sale como violación. Al cerrar: commit en el plugin citado como kimun-plugin-specir:<sha>, tests/test_kimun_plugin_suite.py como evidencia de tests y una materialización hacia el archivo de test del plugin.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1c-el-estado-de-un-elemento-del-spec: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

