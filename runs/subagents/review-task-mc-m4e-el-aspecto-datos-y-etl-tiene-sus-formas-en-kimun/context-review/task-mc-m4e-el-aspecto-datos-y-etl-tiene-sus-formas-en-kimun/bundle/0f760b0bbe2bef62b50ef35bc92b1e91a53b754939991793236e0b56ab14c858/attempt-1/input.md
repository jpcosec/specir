FILE:desk/tasks/task-mc-m4e-el-aspecto-datos-y-etl-tiene-sus-formas-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T11:15:46Z'
  authority: generated
  via: create_document
id: task-mc-m4e-el-aspecto-datos-y-etl-tiene-sus-formas-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- task-mc-m4d-el-aspecto-arquitectura-tiene-sus-formas-en-kimun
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

# mc M4e el aspecto datos y ETL tiene sus formas en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos). API espera Hydra y testeo espera EARL en kimun; dominio (M4b) y arquitectura (M4d) están integrados. Sigue datos y ETL. Por la regla del W3C (decisiones.md, 2026-12-18): un proceso de datos (ETL) es un prov:Activity que lee con prov:used y produce con prov:generated, y una tabla es un dcat:Dataset (closeMatch, como Piece con schema:SoftwareSourceCode).

## Goal

_Describe the concrete result this task must produce._

La ontología de kimun-plugin-specir dice qué es un flujo de datos bien formado, con formas SHACL. Un test del plugin arma un caso que cumple y otro que viola cada forma nueva.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, packages/specir/onto/pkg.edn (a mano: :requires y :provides :shapes; el script solo pone el sha256) y tests/test_plugin.py. Fuera: extractores de ETL, y los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. onto.clj:
   - :require agrega [vocab.dcat :as dcat] si falta (prov ya está).
   - (skos/closeMatch specir.onto/Table dcat/Dataset), junto a la clase Table.
   - Clase nueva specir.onto/DataJob: rdf/type rdfs/Class, rdfs/subClassOf specir.onto/SpecElement y prov/Activity, rdfs/comment "A process that moves or transforms data (an ETL step): it reads tables with prov/used and produces tables with prov/generated."
   - (sh/NodeShape specir.onto/DataJobReadsTables): targetClass DataJob, sh/property path prov/used, sh/minCount 1, sh/class Table.
   - (sh/NodeShape specir.onto/DataJobProducesTables): targetClass DataJob, path prov/generated, sh/minCount 1, sh/class Table.
   - (sh/NodeShape specir.onto/WriteReachesStoredData): targetClass DomainOperation, sh/property path writes con sh/or de dos nodos: (sh/class DomainEntity) y (sh/class Table). El sh/or ya se usa en onto.clj sobre formas con nombre: definir specir.onto/IsADomainEntity y specir.onto/IsATable como NodeShapes con sh/class y usarlas en sh/or, dentro de sh/node o en la propiedad, según lo acepte kimun. Si no lo acepta, reportarlo con la salida.
2. pkg.edn: dcat en :requires (versión "1.0.0" como los demás) y las formas nuevas en :provides :shapes. Después python3 scripts/refresh_manifests.py.
3. tests/test_plugin.py, test_data_and_etl_aspect, armado como test_architecture_aspect:
   - Cumple: table-raw y table-clean Table; job-clean DataJob con prov/used table-raw y prov/generated table-clean; op-save DomainOperation con writes a una DomainEntity y op-log con writes a table-raw.
   - Viola: job-ciego DataJob sin prov/used (Violation DataJobReadsTables); job-mudo con prov/generated a un Handler (Violation DataJobProducesTables); op-mala con writes a un Handler (Violation WriteReachesStoredData).
   - Afirma solo sobre las formas nuevas, filtrando por su nombre.
4. kimun pkg check --lean --format json con "ok": true.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "data_and_etl or architecture or verdict"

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
Cold-bundle de la tarea task-mc-m4e-el-aspecto-datos-y-etl-tiene-sus-formas-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
