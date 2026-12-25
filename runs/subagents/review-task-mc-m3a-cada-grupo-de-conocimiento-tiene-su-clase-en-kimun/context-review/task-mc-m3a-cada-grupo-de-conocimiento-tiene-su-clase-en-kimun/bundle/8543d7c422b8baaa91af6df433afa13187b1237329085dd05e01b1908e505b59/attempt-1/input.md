FILE:desk/tasks/task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T05:20:11Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- desk/drawer/plans/modelo-coherente/m3-grupos.yaml
depends_on: []
pills: []
files:
- kimun-plugin-specir:tests/test_plugin.py
- kimun-plugin-specir:packages/specir/onto/src/specir/onto.clj
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M3a cada grupo de conocimiento tiene su clase en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M3 muda a kimun los 162 átomos de conocimiento de deskops (lista en desk/drawer/plans/modelo-coherente/m3-grupos.yaml). Para eso cada grupo necesita una clase destino en kimun-plugin-specir. specir.onto/Policy no sirve para las políticas de deskops: es una condición de ejecución, con formas que exigen orden o algo que gobernar, y las de deskops son reglas de diseño. Tabla supuesta, a la espera del OK de JP: desk/drawer/plans/modelo-coherente/m3-clases-propuestas.md.

## Goal

_Describe the concrete result this task must produce._

kimun-plugin-specir declara una clase por grupo de conocimiento, con su forma de verificarse, y un test prueba cada una con un ejemplo.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, tests/test_plugin.py y los manifiestos regenerados. Fuera: migrate.sh, mudar átomos, cambiar specir.onto/Policy y tocar specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Se trabaja en el repo /home/jp/proyectos/kimun-plugins/kimun-plugin-specir, en un worktree propio. "Los manifiestos" son los que regenera scripts/refresh_manifests.py.
Tabla de grupos (supuesta mientras JP no la confirme): decisión → Decision; política → Guideline; definición → Term; restricción y estándar → Constraint; capacidad → Capability, que ya existe; "otro" y "no sé" no tienen clase y no se mudan.
Lo que ya existe en packages/specir/onto/src/specir/onto.clj, y se usa tal cual:
- Marcas de verificación:
  - AnchorVerified: implementado exige implemented-by, verified-at y evidenced-by.
  - RuleVerified: implementado exige checked-by-rule y evidenced-by.
  - PersonVerified: implementado exige accepted-by-person, implemented-by y verified-at.
  - Estado: la relación spec-status con valor specir.onto/implementado.
- El reemplazo es dcterms/isReplacedBy.
1. En una sección nueva ";; Knowledge (M3)", escrita igual que las clases de arriba (rdf/type rdfs/Class, rdfs/subClassOf SpecElement, rdfs/comment):
   - specir.onto/Decision, subclase de PersonVerified, con dos relaciones nuevas declaradas igual que accepted-by-person ({:kind :property}): decision-context, el problema que la causó, y decision-consequences, lo que cambia.
   - specir.onto/Guideline, subclase de AnchorVerified. Comentario: "una regla de diseño sobre cómo se construye el sistema, que su código cumple; distinta de Policy, que es una condición de ejecución".
   - specir.onto/Term, subclase de PersonVerified, con (skos/closeMatch specir.onto/Term skos/Concept). Su definición va en skos/definition.
   - specir.onto/Constraint, subclase de RuleVerified. Una norma externa se cita con dcterms/conformsTo.
2. En tests/test_plugin.py, un test nuevo test_each_knowledge_group_has_its_class, armado como los tests de M1 que ya usan _store_workspace y _shape_findings. Declara un elemento de cada clase con spec-status implementado y prueba tres casos:
   (a) Una Decision sin accepted-by-person da una Violation sobre ese elemento (PersonVerifiedIsProven).
   (b) Una Constraint sin checked-by-rule da una Violation (RuleVerifiedIsProven).
   (c) Cuando a las cuatro se les dan las relaciones que su marca exige, ninguna da Violation.
3. Correr python3 scripts/refresh_manifests.py y kimun pkg check --lean.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py

## Done When

_Name the observable condition that makes the task complete._

Pasan los tests del plugin, incluido test_each_knowledge_group_has_its_class con sus tres comprobaciones, y kimun pkg check --lean da ok.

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
Cold-bundle de la tarea task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
