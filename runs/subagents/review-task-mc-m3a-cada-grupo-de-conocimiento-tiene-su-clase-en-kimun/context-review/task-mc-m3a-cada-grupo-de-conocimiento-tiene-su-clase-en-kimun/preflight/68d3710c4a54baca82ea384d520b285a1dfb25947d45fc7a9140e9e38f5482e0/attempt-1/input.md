FILE:desk/tasks/task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T05:18:49Z'
  authority: generated
  via: create_document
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

En packages/specir/onto/src/specir/onto.clj, en una sección nueva ';; Knowledge (M3)', escrita igual que las clases que ya hay (rdf/type rdfs/Class, rdfs/subClassOf, rdfs/comment):
1. specir.onto/Decision, subclase de SpecElement y de PersonVerified. Relaciones nuevas decision-context y decision-consequences ({:kind :property}). El reemplazo usa la relación de reemplazo que ya existe (la de ReplacementIsImplemented). skos/closeMatch a dcterms/PolicyDocument no: sin closeMatch. Grupo destino: decisión.
2. specir.onto/Guideline, subclase de SpecElement y de AnchorVerified. Comentario: una regla de diseño sobre cómo se construye el sistema, que su código cumple; distinta de Policy, que es una condición de ejecución. Grupo destino: política.
3. specir.onto/Term, subclase de SpecElement y de PersonVerified, con skos/closeMatch a skos/Concept. La definición va en skos/definition. Grupo destino: definición.
4. specir.onto/Constraint, subclase de SpecElement y de RuleVerified. Una norma externa se cita con dcterms/conformsTo. Grupos destino: restricción y estándar.
5. capacidad ya tiene specir.onto/Capability: no se toca.
6. En tests/test_plugin.py, un test nuevo test_each_knowledge_group_has_its_class que use _store_workspace o un workspace mínimo, igual que los tests de M1. Declara un elemento de cada clase en estado implementado. Comprueba con _shape_findings: (a) una Decision implementada sin accepted-by-person da una Violation que la nombra; (b) una Constraint implementada sin checked-by-rule da una Violation; (c) con lo que piden, ninguna de las cuatro da Violation.
7. python3 scripts/refresh_manifests.py y kimun pkg check --lean.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py

## Done When

_Name the observable condition that makes the task complete._

Pasan los tests del plugin, incluido test_each_knowledge_group_has_its_class con sus tres comprobaciones, y kimun pkg check --lean da ok.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
