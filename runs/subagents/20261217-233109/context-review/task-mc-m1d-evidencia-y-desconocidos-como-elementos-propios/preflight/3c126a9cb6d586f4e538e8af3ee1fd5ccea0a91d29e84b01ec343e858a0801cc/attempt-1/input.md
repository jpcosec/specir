FILE:desk/tasks/task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios.md
---
sldb:
  by: agent
  at: '2026-12-17T23:30:50Z'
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
- repo-kimun-plugin-specir:1526a62
- tests/test_kimun_plugin_suite.py
- materialization-evidencia-y-desconocidos-como-elementos-propios
depends_on:
- task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea
- task-mc-m1c-el-estado-de-un-elemento-del-spec
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- kimun-plugin-specir:tests/test_plugin.py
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

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, packages/specir/cli y tests/test_plugin.py. Fuera: depender de REA y migrar los campos de texto evidencia y desconocidos que ya existen.

## Implementation Path

_Outline the expected implementation route or affected surface._

Probado en un proyecto temporal el 2026-12-17: compila y da lo que dice Done When. Los campos propios de Evidence salen de la tabla de docs/modelo/rea.md (la entrega M1a); lo de abajo no depende de ella. 1. En onto.clj, agregar [vocab.prov :as prov] al :require, y vocab/prov "1.0.0" al :requires de packages/specir/onto/pkg.edn. 2. Clases specir.onto/Evidence y specir.onto/Unknown, las dos con rdfs/subClassOf prov/Entity. 3. Relaciones {:kind :object}: evidenced-by (el sujeto es el elemento y el objeto es la Evidence; no se declara una inversa), unknown-about (Unknown a elemento), unknown-status (Unknown a concepto) y resolved-by (Unknown a Evidence). De una evidencia a otra se usa prov/wasDerivedFrom, que ya existe. 4. Esquema SKOS specir.onto/UnknownStatus con los conceptos specir.onto/abierto y specir.onto/resuelto, igual que SpecStatus de M1c. 5. Forma UnknownIsComplete sobre Unknown: unknown-about con sh/minCount 1 y sh/maxCount 1; unknown-status con lo mismo y sh/in [specir.onto/abierto specir.onto/resuelto]. 6. Forma ResolvedUnknownHasEvidence sobre Unknown: sh/or [specir.onto/UnknownIsOpen specir.onto/UnknownHasAnAnswer]. Las dos alternativas son formas con nombre, sin targetClass: unknown-status con sh/in [specir.onto/abierto], y resolved-by con sh/minCount 1. 7. En packages/specir/cli/src/specir/cli.clj, un comando (def-command specir unknowns ...) copiado de capabilities: una consulta d-q que junta unknown-status igual a "specir.onto/abierto" con unknown-about, y devuelve el mapa {:count n :unknowns [{:id u :about e}]}; kimun lo serializa solo, igual que el de capabilities, y --format json lo deja en data. No es una vista: kimun no tiene un comando para correr una vista. Al final, python3 scripts/refresh_manifests.py. El test nuevo usa _declared_workspace, _ok y _shape_findings, que ya existen en tests/test_plugin.py.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, kimun specir unknowns muestra un desconocido abierto y no muestra uno resuelto; uno resuelto sin resolved-by sale como shapes/Violation en kimun doctor. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como repo-kimun-plugin-specir:<sha> (el id del registro del desk; sin repo- el cierre no lo encuentra); (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

