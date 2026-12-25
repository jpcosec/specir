FILE:desk/tasks/task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo.md
---
sldb:
  by: agent
  at: '2026-12-17T19:02:15Z'
  authority: generated
  via: create_document
id: task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo
status: draft
summary: ''
tags:
- topic:modelo-coherente
- system:kimun
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/test_kimun_plugin_suite.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0e el lector de kimun lee un spec real completo

## Rationale

_Explain why this task exists or the business driver behind it._

El primer spec real fuera de specIR (deskops, tarea C3) se lee a medias: kimun ve el tipo de cada documento y nada más. Ver desk/drawer/plans/modelo-coherente/primer-uso-real.md.

## Goal

_Describe the concrete result this task must produce._

kimun lee las propiedades, el dueño de cada estado y los contratos de aceptación de un store de sldb, esté el documento en la carpeta que esté.

## Scope

_State what is in scope and what is out of scope._

En kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo: packages/specir/readers, la relación state-of en packages/specir/onto y tests/test_plugin.py. Fuera: los demás hallazgos de primer-uso-real.md (son M4) y cambiar los modelos de Python.

## Implementation Path

_Outline the expected implementation route or affected surface._

Causas, ya comprobadas en packages/specir/readers/src/specir/readers.clj; la salida está en runs/repro/mc-m0e.log. (a) La lectura de documentos usa (files "specir/**/*.md"), y el spec de deskops está en desk/spec/. (b) read-node! no lee el campo entity de StateDoc y EntityAttributeDoc. (c) model-classes traduce todo MaterializationContractDoc a specir.onto/AcceptanceContract, pero solo lo es el que una capacidad cita con accepted_by. Pasos: 1. Cambiar el patrón a (files "**/*.md"). Un nodo se sigue reconociendo porque trae origen. Una relación fuera de specir/ se lee solo si su attributes trae origen, para no tomar relaciones de otros dueños. 2. En onto.clj, (relation state-of "The state is one of the states of the domain entity (UML state machine)." {:kind :object}). 3. En read-node!, si hay entity: con model-classes no alcanza para saber la clase, así que se distingue por field_type, que solo tiene EntityAttributeDoc: con field_type es (s/has-attribute ENTIDAD elemento); sin él es (s/state-of elemento ENTIDAD). La entidad se convierte con la función element, que ya quita el prefijo del modelo. 4. Quitar MaterializationContractDoc de model-classes, y en read-relation!, cuando el tipo es accepted_by, declarar (rdf/type DESTINO specir.onto/AcceptanceContract). 5. python3 scripts/refresh_manifests.py. 6. El test nuevo usa _store_workspace y agrega en la carpeta desk/spec/ una entidad, un estado con entity, y una materialización que nadie cita, inscritos en .sldb/store.yaml como hace test_spec_verdict_over_an_sldb_store.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, el estado de desk/spec queda unido a su entidad con state-of y trae su origen, y la materialización sin citar no tiene tipo. Evidencia de cierre: tests/test_kimun_plugin_suite.py, el commit citado como kimun-plugin-specir:<sha> y un MaterializationContractDoc con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

