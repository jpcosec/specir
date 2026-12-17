FILE:desk/tasks/task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios.md
---
sldb:
  by: agent
  at: '2026-12-17T14:38:46Z'
  authority: generated
  via: save_document_payload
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

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, packages/specir/views y tests/test_plugin.py. Fuera: depender de REA y migrar los campos de texto evidencia y desconocidos que ya existen.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. Los campos salen de la tabla de docs/modelo/rea.md (la entrega M1a). 2. En onto.clj: clases Evidence y Unknown, subclases de prov/Entity; evidenced-by, de un elemento a una o más Evidence; prov/wasDerivedFrom entre evidencias; unknown-about, de un Unknown al elemento; unknown-status, con los conceptos SKOS abierto y resuelto; resolved-by, de un Unknown a la Evidence que lo cierra. 3. Formas SHACL de severidad Violation: un Unknown tiene exactamente un unknown-about y un unknown-status; uno resuelto tiene un resolved-by. 4. En views.clj, la vista open-unknowns, con el mismo tipo de declaración que piece-deps.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, open-unknowns muestra un desconocido abierto y deja de mostrarlo al resolverlo con evidencia; y resolverlo sin evidencia sale como shapes/Violation en kimun doctor. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como kimun-plugin-specir:<sha>; (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

