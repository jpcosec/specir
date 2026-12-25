FILE:desk/tasks/task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T11:18:39Z'
  authority: generated
  via: create_document
id: task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- task-mc-m4e-el-aspecto-datos-y-etl-tiene-sus-formas-en-kimun
depends_on: []
pills: []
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

# mc M4f el aspecto políticas y negocio tiene sus formas en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos), en serie: sigue a datos y ETL (M4e). Por la regla del W3C (decisiones.md, 2026-12-18), una política es ODRL: una odrl/Policy tiene reglas (odrl/permission, odrl/prohibition, odrl/obligation), y cada regla dice su acción (odrl/action) y su objeto (odrl/target). specIR ya tiene Policy (closeMatch odrl/Policy, condición de ejecución) y Guideline (subClassOf odrl/Policy, cómo se construye el sistema), pero ninguna forma exige que digan algo en términos ODRL.

## Goal

_Describe the concrete result this task must produce._

La ontología de kimun-plugin-specir dice qué es una política o una regla de negocio bien formada en términos ODRL, con formas SHACL. Un test del plugin arma un caso que cumple y otro que viola cada forma nueva.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, packages/specir/onto/pkg.edn (a mano: :provides :shapes; luego scripts/refresh_manifests.py desde la raíz del plugin) y tests/test_plugin.py. Fuera: las formas viejas de Policy (PolicyReachesTheInterface y sus dos ramas) quedan como están; los extractores; los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. onto.clj, junto a las formas de Policy (PolicyReachesTheInterface):
   - (sh/NodeShape specir.onto/GuidelineHasARule): targetClass Guideline. Exige al menos una regla: sh/or de tres formas con nombre (GuidelineHasAPermission, GuidelineHasAProhibition, GuidelineHasAnObligation), cada una con sh/property path odrl/permission, odrl/prohibition u odrl/obligation y sh/minCount 1. Es el mismo patrón que PolicyReachesTheInterface con sh/or.
   - (sh/NodeShape specir.onto/RuleNamesItsAction): sh/targetObjectsOf con las tres relaciones de regla (una forma por relación si kimun no acepta varias en un target: RuleNamesItsAction aplicada a odrl/permission, odrl/prohibition y odrl/obligation). sh/property path odrl/action, sh/minCount 1. Severidad Violation.
   - (sh/NodeShape specir.onto/RuleNamesItsTarget): igual de enfocada, path odrl/target, sh/minCount 1, severidad Warning: una regla sin objeto vale para todo, y eso se avisa.
   - Si kimun no acepta sh/targetObjectsOf, usar sh/property sobre Guideline con path odrl/permission (y las otras dos) y sh/node hacia una forma con el action y el target, y reportarlo con la salida.
2. pkg.edn: las formas nuevas en :provides :shapes (odrl ya está en :requires).
3. tests/test_plugin.py, test_policies_and_business_aspect, armado como test_architecture_aspect (el filtro y el formato de hallazgo se copian de ahí):
   - Cumple: guideline-tests Guideline con (odrl/obligation guideline-tests rule-cubrir), rule-cubrir con odrl/action specir.onto/cubrir y odrl/target una DomainOperation; guideline-sin-pron con odrl/prohibition rule-pron, que tiene action y target.
   - Viola: guideline-vacia sin reglas (Violation GuidelineHasARule); guideline-sin-accion con odrl/prohibition rule-muda sin odrl/action (Violation RuleNamesItsAction); guideline-vaga con odrl/permission rule-vaga con action y sin target (Warning RuleNamesItsTarget).
   - Afirma solo sobre las formas nuevas, filtrando por su nombre.
4. kimun pkg check --lean --format json con "ok": true.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "policies_and_business or knowledge or verdict"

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

FILE:instruccion
Cold-bundle de la tarea task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
