FILE:desk/tasks/task-mc-m1f-implementado-exige-comprobacion.md
---
sldb:
  by: agent
  at: '2026-12-17T14:26:19Z'
  authority: generated
  via: create_document
id: task-mc-m1f-implementado-exige-comprobacion
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/deskops.md
depends_on:
- task-mc-m1b-como-se-verifica-lo-que-no-se-ancla
- task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa
pills:
- pill-guardrail-el-spec-no-repite-el-codigo
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files: []
pointers: []
task_type: task.code
phase: mc-f4
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1f implementado exige comprobacion

## Rationale

_Explain why this task exists or the business driver behind it._

Un estado que se puede cambiar sin comprobar nada no dice si el sistema cumple su spec.

## Goal

_Describe the concrete result this task must produce._

Un elemento solo puede estar implementado si cumple la forma de verificarse que declara su clase.

## Scope

_State what is in scope and what is out of scope._

packages/specir/onto y tests del plugin. Fuera: correr las pruebas y recibir el aviso de deskops (M6).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer la tabla de docs/modelo/deskops.md que aceptó JP (M1b). Escribir una forma SHACL por forma de verificarse, severidad Violation, sobre los elementos con estado implementado. Para las que se anclan: un implemented-by, un verified-at y una evidencia de prueba que pasó (clase Evidence de M1d). Para las demás, lo que diga la tabla. Una clase sin forma declarada también viola. Si la tabla pide algo que SHACL no puede expresar, parar y decirlo en la tarea.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, para cada forma de verificarse hay un elemento implementado que cumple y otro que viola. Al cerrar: commit en el plugin citado como kimun-plugin-specir:<sha>, tests/test_kimun_plugin_suite.py como evidencia de tests y una materialización hacia el archivo de test del plugin.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1f-implementado-exige-comprobacion: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

