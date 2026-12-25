FILE:desk/tasks/task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo.md
---
sldb:
  by: agent
  at: '2026-12-17T19:21:14Z'
  authority: generated
  via: save_document_payload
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

kimun lee las propiedades, la entidad de cada estado o atributo y los contratos de aceptación de un store de sldb cuyo spec está en specir/ o en cualquier carpeta llamada spec/ (deskops lo tiene en desk/spec/).

## Scope

_State what is in scope and what is out of scope._

En el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR: packages/specir/readers, la relación of-entity en packages/specir/onto, tests/test_plugin.py y las dos líneas de README.md y AGENTS.md que cuentan las relaciones. Todo el código es Clojure, salvo el test. En specIR no se edita nada: tests/test_kimun_plugin_suite.py solo se corre. Fuera: los demás hallazgos de primer-uso-real.md (son M4) y los modelos de Python de specIR (src/specir/models).

## Implementation Path

_Outline the expected implementation route or affected surface._

Causas, comprobadas en packages/specir/readers/src/specir/readers.clj; la salida está en runs/repro/mc-m0e.log. (a) La lectura de documentos usa (files "specir/**/*.md"), y el spec de deskops está en desk/spec/. (b) read-node! no lee el campo entity de StateDoc y EntityAttributeDoc. (c) El mapa de Clojure model-classes traduce todo MaterializationContractDoc a specir.onto/AcceptanceContract, pero solo lo es el que una capacidad cita con accepted_by. Pasos: 1. Cambiar el patrón a (files "{specir,**/spec}/**/*.md"). No usar "**/*.md": con las 7.500 corridas de deskops la lectura pasa de 9 segundos a 7 minutos. Un documento es un nodo si su frontmatter trae la clave origen. Una relación fuera de specir/ se lee solo si su frontmatter trae attributes.origen no vacío. 2. En onto.clj: (relation of-entity "The state or the attribute is one of the domain entity (UML: a state of its machine, a property of its class)." {:kind :object}). 3. En read-node!, si el frontmatter trae entity (por ejemplo DomainEntityDoc:entity-task): (s/of-entity e (element v)), donde v es ese valor y element le quita el prefijo del modelo. No se usa has-attribute, porque sldb omite los campos vacíos y desde el documento no se distingue un atributo de un estado. 4. Quitar MaterializationContractDoc de model-classes y, en read-relation!, cuando el tipo es accepted_by, declarar (rdf/type b specir.onto/AcceptanceContract). 5. python3 scripts/refresh_manifests.py. 6. Test nuevo al final de tests/test_plugin.py de kimun-plugin-specir: usa _store_workspace y agrega en desk/spec/ una entidad, un estado y un atributo con entity, más una materialización que nadie cita y una relación ajena sin origen, inscritos en .sldb/store.yaml.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

El test nuevo muestra que el estado y el atributo de desk/spec quedan unidos a su entidad con of-entity, que el estado trae su origen, y que ni la materialización sin citar ni la relación ajena se leen. Leer el repo completo de deskops tarda menos de 20 segundos. Evidencia de cierre: tests/test_kimun_plugin_suite.py, el commit del plugin escrito como kimun-plugin-specir: seguido de su sha, y un MaterializationContractDoc con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

