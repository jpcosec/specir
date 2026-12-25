FILE:desk/tasks/task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T12:03:17Z'
  authority: generated
  via: create_document
id: task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- task-mc-m4h-el-aspecto-estilo-y-componentes-tiene-sus-formas-en-kimun
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-pattern-trabajar-en-kimun-plugin-specir
files:
- kimun-plugin-specir:packages/specir/onto/src/specir/onto.clj
- kimun-plugin-specir:packages/specir/onto/pkg.edn
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4i el aspecto linting tiene sus formas en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos). Linting es el último de la lista que no espera a kimun: API espera Hydra y testeo espera EARL. La ontología ya tiene Constraint, que es RuleVerified y cita su norma con dcterms/conformsTo, y la relación checked-by-rule (el elemento lo verifica la forma o regla que lo nombra). Lo que falta es la regla de un linter, por ejemplo C901 de ruff: hoy checked-by-rule solo puede apuntar a formas SHACL. Por la regla del W3C (decisiones.md, 2026-12-18), una regla de linter se identifica con dcterms/identifier (su código) y cita su norma con dcterms/conformsTo, igual que Constraint. El linter que la corre es una Piece.

## Goal

_Describe the concrete result this task must produce._

La ontología de kimun-plugin-specir dice qué es una regla de linter bien formada y cómo respalda una restricción, con formas SHACL. Un test del plugin arma un caso que cumple y otro que viola cada forma nueva.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, packages/specir/onto/pkg.edn (a mano: :provides :shapes; luego scripts/refresh_manifests.py desde la raíz del plugin; después pkg check) y tests/test_plugin.py. Fuera: leer la configuración de ruff o lizard de un proyecto (es un extractor, otra micro), y los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. onto.clj, junto a Constraint:
   - Clase specir.onto/LintRule (rdfs/Class, subClassOf SpecElement). rdfs/comment: una regla de un linter (ruff, lizard, eslint), con su código en dcterms/identifier; respalda una Constraint cuando esta la nombra con checked-by-rule.
   - Relación nueva run-by, (relation run-by "The lint rule is run by the linter piece." {:kind :object}).
   - (sh/NodeShape specir.onto/LintRuleIsRunByALinter): targetClass LintRule, path run-by, minCount 1, maxCount 1, sh/class Piece.
   - (sh/NodeShape specir.onto/LintRuleHasACode): targetClass LintRule, path dcterms/identifier, minCount 1, maxCount 1.
   - (sh/NodeShape specir.onto/LintRuleBacksAConstraint): targetClass LintRule, sh/property con path {sh/inversePath specir.onto/checked-by-rule}, minCount 1 y sh/severity sh/Warning dentro de la propiedad: una regla activa que no respalda ninguna restricción se avisa. Es el patrón de PolicyGovernsSomething.
2. pkg.edn: las tres formas en :provides :shapes. dcterms ya está en :requires.
3. tests/test_plugin.py, test_linting_aspect, armado como test_policies_and_business_aspect (filtro por nombre de forma):
   - Cumple: piece-ruff Piece; lint-c901 LintRule con run-by piece-ruff y (dcterms/identifier lint-c901 "C901"); constraint-complejidad Constraint con checked-by-rule lint-c901.
   - Viola: lint-sin-linter sin run-by (Violation LintRuleIsRunByALinter); lint-sin-codigo sin identifier (Violation LintRuleHasACode); lint-huerfana con run-by y código, y que ninguna Constraint nombra (Warning LintRuleBacksAConstraint).
   - Las formas viejas sobre Constraint (por ejemplo las de RuleVerified) pueden dar hallazgos sobre constraint-complejidad; el test filtra por las formas nuevas y no los toca.
4. kimun pkg check --lean --format json con "ok": true. Si algún test existente empieza a avisar por las formas nuevas, se ajustan sus datos sin tocar sus aserciones y se reporta.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "linting or knowledge or verdict"

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación, pkg check --lean da ok, cada forma nueva tiene un caso que cumple y otro que viola, y test_spec_verdict_over_an_sldb_store sigue pasando sin cambios.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:desk/contexts/pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo.md
---
sldb:
  by: agent
  at: '2026-12-18T08:44:45Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- system:specir
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
---

# Guardrail: sin mocks ni datos fabricados; detenerse ante un bloqueo

## What

_Define the context or guardrail this pill carries._

El entregable no contiene mocks, stubs, constantes falsas, no-ops, datos fabricados ni atajos TODO. Las pruebas validan la salida real contra un store, fixture o golden real, no contra literales que duplican la respuesta esperada.

## Why

_Explain why this context matters for safe execution._

Un cierre verde con datos falsos oculta que la capacidad no existe; el valor de specIR es que el grafo refleje el sistema real.

## When

_Describe when an agent should apply this pill._

En toda tarea de código, durante la implementación y la validación.

## Where

_Name the files, surfaces, or scope this pill applies to._

src/specir/, tests/ y tests/fixtures/.

## How

_Describe the correct way to apply this guidance._

Las pruebas corren contra un store SLDB de prueba real y contra fixtures que son aplicaciones o specs reales. Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo.

## How Not

_Describe the shortcut or failure mode to avoid._

No simular SLDB, el SDK de MCP ni una aplicación de fixture; no escribir pruebas que solo comparan con un literal inline; no marcar como hecho algo que solo está esbozado.

FILE:desk/contexts/pill-pattern-trabajar-en-kimun-plugin-specir.md
---
sldb:
  by: agent
  at: '2026-12-18T08:46:29Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-pattern-trabajar-en-kimun-plugin-specir
status: active
summary: Dónde va cada cosa del plugin, con qué kimun se prueba y qué no compila.
# e.g., language:python, library:pydantic
tags:
- system:specir
- system:kimun
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
---

# Pattern: trabajar en kimun-plugin-specir

## What

_Define the context or guardrail this pill carries._

La ontología, los lectores y las formas de specIR viven en kimun-plugin-specir (hermano de este repo: ../../kimun-plugins/kimun-plugin-specir). Es de specIR, así que sus tareas están en este desk.

## Why

_Explain why this context matters for safe execution._

Son comportamientos de kimun encontrados el 2026-12-17; redescubrirlos cuesta horas.

## When

_Describe when an agent should apply this pill._

En toda tarea que toque el plugin.

## Where

_Name the files, surfaces, or scope this pill applies to._

packages/specir/onto (clases, relaciones, formas), readers (lectura de stores de sldb), views (consultas), cli (comandos); tests/test_plugin.py y tests/fixtures/blog-store.

## How

_Describe the correct way to apply this guidance._

Probar con KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun pytest -q tests/test_plugin.py. Tras editar un paquete, python3 scripts/refresh_manifests.py y KIMUN_NO_RESIDENT=1 kimun pkg check --lean. El veredicto global es kimun doctor --format json, categoría shapes; el de un hecho es (operational-value id {:context "specir.onto"}). La severidad va en cada property shape. Una alternativa de rutas se escribe {sh/alternativePath [...]}; sh/or solo acepta formas con nombre.

## How Not

_Describe the shortcut or failure mode to avoid._

No usar el kimun de ~/.local/bin (2.0.0-alpha.1): no encuentra el validador SHACL. No pasar una relación como valor: son macros. No llamar a validate-shapes ni a operational-value desde un def-command: no están disponibles ahí. No repetir en Datalog una regla que ya es forma.

FILE:instruccion
Cold-bundle de la tarea task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
