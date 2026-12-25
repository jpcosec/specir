FILE:desk/tasks/task-mc-m4d-el-aspecto-arquitectura-tiene-sus-formas-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T11:01:15Z'
  authority: generated
  via: create_document
id: task-mc-m4d-el-aspecto-arquitectura-tiene-sus-formas-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- task-mc-m4b-el-aspecto-dominio-y-herencia-tiene-sus-formas-en-kimun
- src/specir/data/rules.yaml
depends_on: []
pills: []
files:
- kimun-plugin-specir:packages/specir/onto/src/specir/onto.clj
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4d el aspecto arquitectura tiene sus formas en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos). API espera Hydra y testeo espera EARL en kimun (notas en su inbox del 2026-12-18), así que sigue arquitectura. El W3C no tiene una ontología de arquitectura: Piece y Environment siguen como clases propias, con Piece closeMatch schema:SoftwareSourceCode. Lo que sí da el W3C es cómo marcar algo retirado: owl:deprecated. specIR ya tiene una regla de sldb que es un caso particular (src/specir/data/rules.yaml, rule-specir-graph-ui-does-not-depend-on-pron: graph_ui no depende de pron, que está archivado). Se roba y se generaliza.

## Goal

_Describe the concrete result this task must produce._

La ontología de kimun-plugin-specir dice qué es una arquitectura bien formada, con formas SHACL: ninguna pieza depende de una pieza deprecada, depends-on une piezas y activates va de un entorno a una pieza. Un test del plugin arma un caso que cumple y otro que viola cada forma nueva.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, tests/test_plugin.py y los manifiestos (pkg.edn). Fuera: retirar la regla de sldb de specIR (eso es M7), el extractor de dependencias y los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. onto.clj, junto a las clases Piece y Environment:
   - Un rdfs/comment en Piece que diga que una pieza archivada se marca (owl/deprecated <pieza> true) y, si la reemplaza otra, (dcterms/isReplacedBy <pieza> <otra>).
   - (sh/NodeShape specir.onto/NoDependencyOnADeprecatedPiece): targetClass Piece, sh/property con path depends-on y sh/node specir.onto/PieceNotDeprecated. A su vez, (sh/NodeShape specir.onto/PieceNotDeprecated) dice sh/not con sh/property path owl/deprecated sh/hasValue true. Si kimun no acepta sh/not o sh/node anidado, usar la forma equivalente que acepte (por ejemplo sh/property con path owl/deprecated y sh/in [false] en el nodo destino) y reportarlo.
   - (sh/NodeShape specir.onto/PieceDependsOnPieces): targetClass Piece, path depends-on, sh/class Piece.
   - (sh/NodeShape specir.onto/EnvironmentActivatesPieces): targetClass Environment, path activates, sh/class Piece.
   - Que owl/ esté en el :require del ns de onto.clj (si no está, agregarlo).
2. tests/test_plugin.py, test_architecture_aspect, armado como test_domain_and_inheritance_aspect (mismo archivo):
   - Cumple: piece-ui depends-on piece-api; piece-api depends-on piece-db; env-prod activates piece-ui y piece-api; piece-viejo con (owl/deprecated piece-viejo true) y (dcterms/isReplacedBy piece-viejo piece-api), del que nadie depende. Ninguna violación de las formas nuevas.
   - Viola: piece-legado depends-on piece-viejo, que da Violation de NoDependencyOnADeprecatedPiece; piece-raro depends-on un Handler, que da Violation de PieceDependsOnPieces; env-malo activates un Handler, que da Violation de EnvironmentActivatesPieces.
   - Como en M4b, el test afirma solo sobre las formas nuevas, filtrando por su nombre.
3. python3 scripts/refresh_manifests.py desde la raíz del plugin y kimun pkg check --lean --format json con "ok": true.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "architecture or domain_and_inheritance or verdict"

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
Cold-bundle de la tarea task-mc-m4d-el-aspecto-arquitectura-tiene-sus-formas-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
