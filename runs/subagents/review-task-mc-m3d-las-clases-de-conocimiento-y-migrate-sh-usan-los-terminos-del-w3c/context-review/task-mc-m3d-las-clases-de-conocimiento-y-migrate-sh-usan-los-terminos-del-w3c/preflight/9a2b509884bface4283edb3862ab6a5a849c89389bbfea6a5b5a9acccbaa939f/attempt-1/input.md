FILE:desk/tasks/task-mc-m3d-las-clases-de-conocimiento-y-migrate-sh-usan-los-terminos-del-w3c.md
---
sldb:
  by: agent
  at: '2026-12-18T06:16:11Z'
  authority: generated
  via: create_document
id: task-mc-m3d-las-clases-de-conocimiento-y-migrate-sh-usan-los-terminos-del-w3c
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun
- task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia
- desk/drawer/plans/modelo-coherente/decisiones.md
depends_on: []
pills: []
files:
- scripts/migrate.sh
- tests/test_migrate.py
- docs/modelo/migrate.md
- kimun-plugin-specir:packages/specir/onto/src/specir/onto.clj
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M3d las clases de conocimiento y migrate.sh usan los terminos del W3C

## Rationale

_Explain why this task exists or the business driver behind it._

JP decidió el 2026-12-18 que las preguntas de modelado se responden con las ontologías del W3C (desk/drawer/plans/modelo-coherente/decisiones.md, sección "la tabla de M3 se responde con el W3C"). M3a (kimun-plugin-specir b8981f4) y M3b (specIR e8a4fac9) usaron dos atajos: Term con skos/closeMatch en vez de ser un skos:Concept, y el origen como texto en dcterms/source en vez de prov:wasDerivedFrom.

## Goal

_Describe the concrete result this task must produce._

En kimun-plugin-specir, Term es subclase de skos/Concept y Guideline es subclase de odrl/Policy. migrate.sh declara el origen de cada átomo con prov/wasDerivedFrom hacia un nodo prov/Entity, y cada Term con skos/inScheme en un esquema de specIR.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, tests/test_plugin.py y los manifiestos. specIR: scripts/migrate.sh, docs/modelo/migrate.md y tests/test_migrate.py. Fuera: la mudanza real (M3c) y las formas SHACL de cada restricción concreta.

## Implementation Path

_Outline the expected implementation route or affected surface._

Dos worktrees, uno por repo, en serie: primero el plugin.
Plugin (onto.clj):
1. Cambiar (skos/closeMatch specir.onto/Term skos/Concept) por (rdfs/subClassOf specir.onto/Term skos/Concept).
2. Agregar (rdfs/subClassOf specir.onto/Guideline odrl/Policy). Actualizar su comentario: es una política ODRL sobre cómo se construye el sistema; lo que exige va como odrl/duty y lo que prohíbe como odrl/prohibition. Sigue distinta de specir.onto/Policy, que es una condición de ejecución.
3. Declarar el esquema (rdf/type specir.onto/Vocabulario skos/ConceptScheme), con su rdfs/comment.
4. En test_each_knowledge_group_has_its_class, agregar dos comprobaciones: con kimun declare read o una consulta, el Term del test es instancia de skos/Concept por herencia (o, si kimun no infiere subClassOf, la relación subClassOf está declarada), y la Guideline es subclase de odrl/Policy. Los casos (a), (b) y (c) siguen igual.
5. scripts/refresh_manifests.py y kimun pkg check --lean.
specIR (migrate.sh), después de integrar el plugin:
6. En vez de (dcterms/source <id> "deskops:...@sha"), declarar (prov/wasDerivedFrom <id> <nodo>) y (rdf/type <nodo> prov/Entity). El nodo es deskops.atoms/<id del átomo>. El texto deskops:desk/atoms/<ruta>@<sha> queda en (dcterms/identifier <nodo> "...").
7. A cada Term agregarle (skos/inScheme <id> specir.onto/Vocabulario).
8. Actualizar docs/modelo/migrate.md (la sección que explicaba dcterms/source) y tests/test_migrate.py, que tiene que comprobar wasDerivedFrom e inScheme.
9. Repetir el ensayo como en M3b sobre /tmp/m3d-ensayo, con su log en runs/repro/m3d-ensayo.log. Debe dar 147 mudados, declare read sin errores, 147 prov/wasDerivedFrom y 21 skos/inScheme.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k knowledge
- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_migrate.py

## Done When

_Name the observable condition that makes the task complete._

Pasan las dos validaciones y kimun pkg check --lean da ok. runs/repro/m3d-ensayo.log muestra 147 mudados con 147 wasDerivedFrom y 21 inScheme, y migrate.sh ya no escribe dcterms/source.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m3d-las-clases-de-conocimiento-y-migrate-sh-usan-los-terminos-del-w3c. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
