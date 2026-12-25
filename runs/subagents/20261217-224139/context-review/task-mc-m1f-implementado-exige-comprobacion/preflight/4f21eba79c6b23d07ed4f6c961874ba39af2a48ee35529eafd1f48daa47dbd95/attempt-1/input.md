FILE:desk/tasks/task-mc-m1f-implementado-exige-comprobacion.md
---
sldb:
  by: agent
  at: '2026-12-17T19:30:58Z'
  authority: generated
  via: save_document_payload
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
- task-mc-m1c-el-estado-de-un-elemento-del-spec
- task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios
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

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto y tests/test_plugin.py. Fuera: ejecutar las pruebas del sistema que el spec describe y recibir el aviso de deskops (los dos son M6). Las pruebas del plugin sí se corren.

## Implementation Path

_Outline the expected implementation route or affected surface._

Entradas: la tabla clase por clase de docs/modelo/deskops.md (entrega de M1b), las relaciones evidenced-by y Evidence (M1d), implemented-by y verified-at (M1e), y spec-status (M1c). Decidido por JP el 2026-12-17 (decisiones.md, M1b): la comprobación la hace el motor SHACL/OWL de kimun, no código nuestro; toda política se verifica con ancla; la aceptación de una persona vence cuando el elemento cambia; y tiene que ser extensible: una clase nueva, o una forma de verificarse nueva, se agrega declarando hechos y una forma SHACL, sin editar las que ya existen. 1. En onto.clj, una relación verified-by-form de cada clase a su forma de verificarse, copiada de la tabla. 2. Una forma SHACL por forma de verificarse, severidad Violation, que aplica solo a elementos con spec-status implementado. Para ancla: al menos un implemented-by, un verified-at y un evidenced-by. Para persona: quién y cuándo aceptó, más el ancla al texto aceptado; si kimun declare anchors da mutated, la aceptación venció. 3. Un elemento implementado de una clase sin verified-by-form también viola; una clase sin elementos implementados no. Si algo de la tabla no se puede expresar en SHACL, anotarlo con deskops edit task en el campo summary y parar.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, para cada forma de verificarse hay un elemento implementado que cumple y otro que viola; y una clase inventada en el proyecto de prueba, que solo declara su verified-by-form, queda cubierta sin tocar el paquete. Al cerrar: commit en el plugin citado como repo-kimun-plugin-specir:<sha>, tests/test_kimun_plugin_suite.py como evidencia de tests y una materialización hacia el archivo de test del plugin.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1f-implementado-exige-comprobacion: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

