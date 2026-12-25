FILE:desk/tasks/task-mc-m1g-versiones-y-migraciones-de-un-elemento.md
---
sldb:
  by: agent
  at: '2026-12-17T20:19:59Z'
  authority: generated
  via: save_document_payload
id: task-mc-m1g-versiones-y-migraciones-de-un-elemento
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
- task-mc-m1f-implementado-exige-comprobacion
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
phase: mc-f5
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1g versiones y migraciones de un elemento

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: hay que poder declarar que una función está en un lugar y va a migrar a otro, o documentar distintas versiones de una interfaz.

## Goal

_Describe the concrete result this task must produce._

El spec dice qué versión está vigente, cuál viene y qué reemplaza a qué.

## Scope

_State what is in scope and what is out of scope._

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, packages/specir/cli y tests/test_plugin.py. Fuera: hacer la migración del código.

## Implementation Path

_Outline the expected implementation route or affected surface._

Nada de esto existe todavía en kimun-plugin-specir: esta tarea lo escribe. La sintaxis de los pasos ya se comprobó aparte, así que se puede copiar tal cual. 1. En onto.clj, agregar [vocab.dcterms :as dcterms] al :require, y vocab/dcterms "1.0.0" al :requires de packages/specir/onto/pkg.edn. 2. No se declaran relaciones para versiones: se usan prov/wasRevisionOf (la nueva a la vieja) y dcterms/isReplacedBy (la que se va a la que la sustituye), que ya existen. 3. Una migración abierta es un elemento con isReplacedBy hacia uno que está por-implementar. 4. Relación nueva retirement-reason {:kind :property}. 5. Formas con nombre, sin targetClass: IsNotRetired (spec-status con sh/in [por-implementar implementado]), HasAReplacement (dcterms/isReplacedBy con sh/minCount 1), HasARetirementReason (retirement-reason con sh/minCount 1), IsImplemented (spec-status con sh/minCount 1 y sh/in [implementado]) y ReplacementsAreImplemented (dcterms/isReplacedBy con sh/node specir.onto/IsImplemented). 6. Dos formas sobre SpecElement, Violation: RetiredElementSaysWhy con sh/or [IsNotRetired HasAReplacement HasARetirementReason], y ReplacementIsImplemented con sh/or [IsNotRetired ReplacementsAreImplemented]. Todos los nombres van con el prefijo specir.onto/. 7. En cli.clj, un comando (def-command specir migrations ...) copiado de capabilities: una consulta d-q que junta "vocab.dcterms/isReplacedBy" con spec-status igual a "specir.onto/por-implementar" en el reemplazo, y responde {:count n :migrations [{:from viejo :to nuevo}]}. No es una vista: kimun no tiene un comando para correr una vista. Al final, python3 scripts/refresh_manifests.py. El test nuevo usa _declared_workspace, _ok y _shape_findings, que ya existen en tests/test_plugin.py.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, dos versiones de una InterfaceScreen conviven, kimun specir migrations las muestra, y retirar la vieja con la nueva por implementar sale como shapes/Violation en kimun doctor. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como repo-kimun-plugin-specir:<sha> (el id del registro del desk); (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1g-versiones-y-migraciones-de-un-elemento: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

