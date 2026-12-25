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

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
