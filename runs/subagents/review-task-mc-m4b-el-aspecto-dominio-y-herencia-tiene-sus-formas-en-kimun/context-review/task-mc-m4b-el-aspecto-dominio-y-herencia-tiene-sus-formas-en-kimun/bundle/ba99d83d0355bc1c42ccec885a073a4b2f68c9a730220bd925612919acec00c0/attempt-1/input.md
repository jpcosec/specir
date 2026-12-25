FILE:desk/tasks/task-mc-m4b-el-aspecto-dominio-y-herencia-tiene-sus-formas-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T10:43:32Z'
  authority: generated
  via: save_document_payload
id: task-mc-m4b-el-aspecto-dominio-y-herencia-tiene-sus-formas-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- desk/drawer/plans/modelo-coherente/decisiones.md
- desk/drawer/plans/modelo-coherente/README.md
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

# mc M4b el aspecto dominio y herencia tiene sus formas en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos del software (task-mc-m4-todos-los-aspectos), uno por micro y en serie porque editan la misma ontología. El aspecto API va primero en la lista, pero espera que kimun compile Hydra sin perder expects, returns y supportedOperation (README del plan, sección API). Dominio y herencia no espera nada. Por la regla del W3C (decisiones.md, 2026-12-18), la herencia entre entidades es rdfs:subClassOf entre elementos DomainEntity: OWL 2 permite usar el mismo término como individuo y como clase (punning). No hace falta una relación propia.

## Goal

_Describe the concrete result this task must produce._

La ontología de kimun-plugin-specir dice qué es una entidad de dominio bien formada, incluida su herencia, con formas SHACL. Un test del plugin arma un caso que cumple y otro que viola cada forma nueva.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, tests/test_plugin.py y los manifiestos. Fuera: el extractor de Django (leer la herencia de los modelos es otra micro), el aspecto API y los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._


1. onto.clj, en la sección del dominio, junto a EntityIsPersisted y EntityHasAttributes. Agregar:
   - Un rdfs/comment en DomainEntity que diga que una entidad que hereda de otra se declara con (rdfs/subClassOf hija madre) entre los dos elementos (OWL 2 punning).
   - (sh/NodeShape specir.onto/EntitySpecializesAnEntity): targetClass DomainEntity, sh/property con path rdfs/subClassOf y sh/class DomainEntity. Una entidad solo hereda de otra entidad del dominio; heredar de SpecElement, de una marca de verificación o de otra cosa es una violación. Las subclases de la ontología, como DomainEntity subClassOf SpecElement, son clases y no instancias de DomainEntity, así que la forma no las toca. Si kimun las toma igual como foco, se ajusta el target y se reporta.
   - (sh/NodeShape specir.onto/EntityHasOneParent): path rdfs/subClassOf, sh/maxCount 1, severidad Warning. La herencia múltiple de clases se avisa, porque el ORM del blog (Django) no la usa sin mixins.
   - (sh/NodeShape specir.onto/AttributeBelongsToOneEntity): targetClass EntityAttribute, path of-entity, minCount 1 y maxCount 1.
2. tests/test_plugin.py, test_domain_and_inheritance_aspect, armado como test_each_knowledge_group_has_its_class (_declared_workspace y _shape_findings). Declara:
   - Cumple: entity-base y entity-post DomainEntity, con (rdfs/subClassOf entity-post entity-base), cada una con un atributo (has-attribute y of-entity) y persisted-in a una tabla. Ninguna violación ni aviso de las formas nuevas.
   - Viola: (rdfs/subClassOf entity-mala specir.onto/Handler), que da Violation de EntitySpecializesAnEntity; entity-doble con dos padres, que da Warning de EntityHasOneParent; un EntityAttribute sin of-entity, que da Violation de AttributeBelongsToOneEntity.
   - Con eso, cada forma nueva tiene un caso que cumple y otro que viola.
3. scripts/refresh_manifests.py y kimun pkg check --lean.
Aclaraciones:
- EntityHasOneParent tiene targetClass DomainEntity.
- entity-mala y entity-doble se declaran DomainEntity (rdf/type). Los padres de entity-doble son entity-base y entity-otra, las dos DomainEntity.
- Si kimun toma como foco las clases de la ontología, se usa sh/targetSubjectsOf rdfs/subClassOf con un sh/class DomainEntity sobre el foco, y se dice en el reporte al coordinador.
- Línea base de test_spec_verdict_over_an_sldb_store: la que ese mismo test ya afirma (un solo shapes/Warning sobre el control, y las dos violaciones del caso roto). Basta con que siga pasando sin cambios.
- Los helpers están en tests/test_plugin.py del plugin y se leen ahí. decisiones.md está en specIR, en desk/drawer/plans/modelo-coherente/.
- Manifiestos: los pkg.edn que reescribe python3 scripts/refresh_manifests.py, corrido desde la raíz de kimun-plugin-specir. ok es "ok": true en kimun pkg check --lean --format json.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "domain_and_inheritance or knowledge or verdict"

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación y kimun pkg check --lean da ok. Cada forma nueva tiene en el test un caso que cumple y otro que viola, y test_spec_verdict_over_an_sldb_store sigue dando lo mismo sobre el blog.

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
Cold-bundle de la tarea task-mc-m4b-el-aspecto-dominio-y-herencia-tiene-sus-formas-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
