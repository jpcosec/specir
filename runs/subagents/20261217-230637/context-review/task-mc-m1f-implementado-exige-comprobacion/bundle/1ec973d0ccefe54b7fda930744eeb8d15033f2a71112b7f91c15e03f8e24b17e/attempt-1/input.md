FILE:desk/tasks/task-mc-m1f-implementado-exige-comprobacion.md
---
sldb:
  by: agent
  at: '2026-12-17T23:05:53Z'
  authority: generated
  via: save_document_payload
id: task-mc-m1f-implementado-exige-comprobacion
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/deskops.md
depends_on:
- task-mc-m1b-como-se-verifica-lo-que-no-se-ancla
- task-mc-m1c-el-estado-de-un-elemento-del-spec
- task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios
- task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa
pills:
- pill-guardrail-el-spec-no-repite-el-codigo
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- ../../kimun-plugins/kimun-plugin-specir/packages/specir/onto/src/specir/onto.clj
- ../../kimun-plugins/kimun-plugin-specir/packages/specir/onto/pkg.edn
- ../../kimun-plugins/kimun-plugin-specir/tests/test_plugin.py
pointers: []
task_type: task.code
phase: mc-f4
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1f implementado exige comprobacion

## Rationale

_Explain why this task exists or the business driver behind it._

Un estado que se puede cambiar sin comprobar nada no dice si el sistema cumple su spec.

## Goal

_Describe the concrete result this task must produce._

Un elemento solo puede estar implementado si cumple la forma de verificarse que declara su clase.

## Scope

_State what is in scope and what is out of scope._

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto y tests/test_plugin.py. tests/test_kimun_plugin_suite.py, de specIR, solo se corre y no se edita. Fuera: ejecutar las pruebas del sistema que el spec describe, recibir el aviso de deskops (los dos son M6) y crear las clases nuevas de M3.

## Implementation Path

_Outline the expected implementation route or affected surface._

Entradas, ya en la rama mc-m1 del plugin: spec-status (M1c), Evidence y evidenced-by (M1d), implemented-by y verified-at (M1e). Decidido por JP el 2026-12-17 (desk/drawer/plans/modelo-coherente/decisiones.md): comprueba el motor SHACL de kimun, no código nuestro; toda política se verifica con ancla; la aceptación de una persona vence cuando el texto aceptado cambia; y es extensible: una clase nueva elige su forma con un solo hecho, sin editar el paquete. 1. En onto.clj, cuatro clases marcadoras, subclases de SpecElement: AnchorVerified, RuleVerified, PartsVerified y PersonVerified. Cada clase del spec elige su forma con rdfs/subClassOf hacia una de ellas, según esta tabla (la de M1b): AnchorVerified para InterfaceControl, InterfaceAction, InterfaceField, InterfaceState, InterfaceMachine, InterfaceComponent, InterfaceInstance, ApiOperation, ApiField, Handler, DomainOperation, AcceptanceContract, Policy, State, DomainEntity, EntityAttribute y Table; PartsVerified para InterfaceView, InterfaceScreen y Capability; RuleVerified para Piece; PersonVerified para Environment. Evidence, Unknown y Link no eligen forma, porque no son elementos que se implementen. 2. Tres relaciones nuevas: has-part (elemento a elemento, {:kind :object}), checked-by-rule (elemento a la forma SHACL o regla que lo comprueba, {:kind :object}) y accepted-by-person (quién aceptó, {:kind :property}). 3. Una forma SHACL por marcadora, con severidad Violation y sh/targetClass en la marcadora. SHACL aplica sh/targetClass también a las instancias de sus subclases, y eso es lo que la hace extensible. Cada forma es sh/or [ElementIsNotImplemented, <lo que exige>], donde ElementIsNotImplemented es una forma con nombre: spec-status distinto de implementado (sh/not de spec-status con sh/hasValue implementado). Lo que exige cada una: AnchorVerified, implemented-by, verified-at y evidenced-by, al menos uno de cada uno. RuleVerified, checked-by-rule y evidenced-by, al menos uno de cada uno. PartsVerified, al menos un has-part, y que cada parte tenga spec-status implementado (sh/property con sh/path has-part y sh/node a una forma con sh/hasValue implementado). PersonVerified, accepted-by-person, implemented-by (el ancla al texto aceptado) y verified-at (el commit de la aceptación). La aceptación vence igual que un ancla: kimun declare anchors --since <verified-at> da mutated; eso no es SHACL y no se programa acá. 4. Una forma ImplementedElementHasAForm sobre SpecElement, también con severidad Violation: sh/or [ElementIsNotImplemented, sh/class AnchorVerified, sh/class RuleVerified, sh/class PartsVerified, sh/class PersonVerified]. Así viola un elemento implementado de una clase que no eligió forma. 5. Las restricciones van dentro de sh/property [{sh/path ...}], porque pySHACL no acepta sh/path directo en una NodeShape. Agregar las formas nuevas a :provides :shapes de pkg.edn, y correr python3 scripts/refresh_manifests.py. 6. Un test nuevo en tests/test_plugin.py, con _declared_workspace y _shape_findings como el de M1c. Para cada una de las cuatro formas, un elemento implementado que cumple (no aparece en las violaciones) y otro que viola (aparece con el nombre de su forma). Además, una clase app.specir/Inventada, declarada en el proyecto de prueba y no en el paquete, con dos hechos: (rdf/type app.specir/Inventada rdfs/Class) y (rdfs/subClassOf app.specir/Inventada specir.onto/PersonVerified). Un elemento suyo, con rdf/type app.specir/Inventada, spec-status implementado y sin aceptación, da Violation de la forma de PersonVerified. Todo lo que cada forma exige es obligatorio: no hay requisitos opcionales. Las clases nuevas de M3 (Arquitectura, Estilo, ADR, Objetivo de negocio) no se crean acá.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

El test nuevo pasa: para cada una de las cuatro formas, el elemento que cumple no aparece en las violaciones y el que viola sí. La clase inventada, que solo declara su subclase, queda cubierta sin tocar el paquete. Los tests del plugin y kimun pkg check --lean pasan.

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

FILE:desk/contexts/pill-guardrail-el-spec-no-repite-el-codigo.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:16Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-el-spec-no-repite-el-codigo
status: active
summary: El spec declara lo que está más arriba del código y se ancla a su docstring.
# e.g., language:python, library:pydantic
tags:
- system:specir
- topic:modelo
pointers: []
---

# Guardrail: el spec no repite el código

## What

_Define the context or guardrail this pill carries._

El código se autodocumenta con docstrings, tipos y tests. El spec declara lo que el código no dice solo (objetivo, regla, política, decisión) y se ancla al docstring que lo implementa.

## Why

_Explain why this context matters for safe execution._

Decisión de JP, 2026-12-17. Un spec que copia el código se desactualiza y deja al código como fuente de verdad del spec.

## When

_Describe when an agent should apply this pill._

Al agregar una clase, una propiedad, un extractor o un documento de spec.

## Where

_Name the files, surfaces, or scope this pill applies to._

kimun-plugin-specir (packages/specir/onto y readers) y src/specir/extract de specIR.

## How

_Describe the correct way to apply this guidance._

De lo extraído se guarda la identidad, lo esencial y el ancla. El detalle se lee por el ancla. El ancla a un método se escribe (at "ruta.py" {:docstring "Clase.metodo"}).

## How Not

_Describe the shortcut or failure mode to avoid._

No copiar firmas, columnas ni cuerpos al spec. No crear nodos que solo describan código. No usar "átomo" como clase: cada hecho lleva la suya (decisión, política, restricción).

FILE:desk/contexts/pill-pattern-trabajar-en-kimun-plugin-specir.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:27Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-pattern-trabajar-en-kimun-plugin-specir
status: active
summary: Dónde va cada cosa del plugin, con qué kimun se prueba y qué no compila.
# e.g., language:python, library:pydantic
tags:
- system:specir
- system:kimun
pointers: []
---

# Pattern: trabajar en kimun-plugin-specir

## What

_Define the context or guardrail this pill carries._

La ontología, los lectores y las formas de specIR viven en kimun-plugin-specir (hermano de este repo: ../../kimun-plugins/kimun-plugin-specir). Es de specIR, así que sus tareas están en este desk.

## Why

_Explain why this context matters for safe execution._

Son comportamientos de kimun encontrados el 2026-12-17; redescubrirlos cuesta horas.

## When

_Describe when an agent should apply this pill._

En toda tarea que toque el plugin.

## Where

_Name the files, surfaces, or scope this pill applies to._

packages/specir/onto (clases, relaciones, formas), readers (lectura de stores de sldb), views (consultas), cli (comandos); tests/test_plugin.py y tests/fixtures/blog-store.

## How

_Describe the correct way to apply this guidance._

Probar con KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun pytest -q tests/test_plugin.py. Tras editar un paquete, python3 scripts/refresh_manifests.py y KIMUN_NO_RESIDENT=1 kimun pkg check --lean. El veredicto global es kimun doctor --format json, categoría shapes; el de un hecho es (operational-value id {:context "specir.onto"}). La severidad va en cada property shape. Una alternativa de rutas se escribe {sh/alternativePath [...]}; sh/or solo acepta formas con nombre.

## How Not

_Describe the shortcut or failure mode to avoid._

No usar el kimun de ~/.local/bin (2.0.0-alpha.1): no encuentra el validador SHACL. No pasar una relación como valor: son macros. No llamar a validate-shapes ni a operational-value desde un def-command: no están disponibles ahí. No repetir en Datalog una regla que ya es forma.

FILE:desk/contexts/pill-guardrail-primero-el-estandar-y-lo-que-ya-existe.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:38Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
status: active
summary: Antes de inventar un término se busca en los estándares que kimun compila;
  de otras herramientas se toma lo bueno.
# e.g., language:python, library:pydantic
tags:
- system:specir
- topic:estandares
pointers: []
---

# Guardrail: primero el estándar y lo que ya existe

## What

_Define the context or guardrail this pill carries._

Cada término nuevo sale de un estándar si hay uno. De una herramienta externa se toman sus contratos y formatos, sin depender de ella entera.

## Why

_Explain why this context matters for safe execution._

Decisiones de JP: ontología primero con estándares W3C (2026-12-14), robar y no imitar (2026-12-17), Hydra para describir APIs (2026-12-17).

## When

_Describe when an agent should apply this pill._

Al nombrar una clase, una relación o un estado.

## Where

_Name the files, surfaces, or scope this pill applies to._

kimun docs/v2/17-estandares.md (qué estándar cumple cada rol) y resources/kimun/vocab (compilados); docs/modelo/README.md §4 de specIR (estándar por aspecto).

## How

_Describe the correct way to apply this guidance._

Buscar el rol en el manual de kimun; si el estándar está compilado, usar su término o declarar una correspondencia skos. Si falta, pedirlo por el inbox de kimun.

## How Not

_Describe the shortcut or failure mode to avoid._

No inventar un término que PROV-O, SHACL, SKOS, SCXML, ODRL, Web Annotation o Hydra ya tienen. No compilar una copia propia de un vocabulario.

FILE:desk/contexts/pill-guardrail-pruebas-por-nivel.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-pruebas-por-nivel
status: active
summary: La micro corre solo su test; la suite completa corre una vez al cerrar la
  fase.
# e.g., language:python, library:pydantic
tags:
- topic:pruebas
pointers: []
---

# Guardrail: pruebas por nivel

## What

_Define the context or guardrail this pill carries._

Una microtarea valida con el archivo de test que toca. La suite completa corre una sola vez, en la integración de la fase.

## Why

_Explain why this context matters for safe execution._

El 2026-12-16 en antonia-lab cada micro corrió todo y en cinco horas se integraron 2 de 16 pantallas.

## When

_Describe when an agent should apply this pill._

Al redactar la Validation y al ejecutar una micro.

## Where

_Name the files, surfaces, or scope this pill applies to._

El campo Validation de las tareas y las fases del Board.

## How

_Describe the correct way to apply this guidance._

Correr el comando de Validation tal cual. Los tests de Python de specIR usan el Python de anaconda y PYTHONHASHSEED=0.

## How Not

_Describe the shortcut or failure mode to avoid._

No copiar en una micro el Done When de su macro. No correr la suite completa en una micro. No usar el .venv del repo: tiene un sldb viejo.

FILE:desk/contexts/pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk.md
---
sldb:
  by: agent
  at: '2026-12-17T14:22:27Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
status: active
summary: Frontera de edición de las tareas de specIR.
# e.g., language:python, library:pydantic
tags:
- system:specir
pointers: []
---

# Guardrail: los cambios en otros repos se piden por su desk

## What

_Define the context or guardrail this pill carries._

Una tarea de specIR solo crea o modifica archivos dentro de los dos repos de specIR: este y kimun-plugin-specir. Lo que deba cambiar en SLDB, kimun, graph_ui, deskops u otro repo se pide con un mensaje a su desk y se registra como evidencia.

## Why

_Explain why this context matters for safe execution._

Cada desk es dueño de sus tareas; editar otro repo desde aquí salta sus gates y deja el cambio sin dueño.

## When

_Describe when an agent should apply this pill._

Cuando una tarea detecta una carencia en SLDB o en kimun, o necesita que otro repo cambie.

## Where

_Name the files, surfaces, or scope this pill applies to._

Fuera de specIR: sldb/, kimun/, UIs/graph_ui/, deskops/ y los stores de otros repos.

## How

_Describe the correct way to apply this guidance._

deskops message send --to <repo> con el pedido concreto y la referencia a la tarea de specIR; el criterio de validación de la tarea se cumple con la evidencia del cambio hecho por el otro repo.

## How Not

_Describe the shortcut or failure mode to avoid._

No editar archivos de otros repos; no listar rutas de otros repos en el campo files de una tarea de specIR; no dar por cumplido un criterio externo sin evidencia.

FILE:desk/contexts/pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo.md
---
sldb:
  by: agent
  at: '2026-11-12T01:22:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- workspace:desk
- system:specir
---

# Guardrail: sin mocks ni datos fabricados; detenerse ante un bloqueo

## What

_Define the context or guardrail this pill carries._

El entregable no contiene mocks, stubs, constantes falsas, no-ops, datos fabricados ni atajos TODO. Las pruebas validan la salida real contra un store, fixture o golden real, no contra literales que duplican la respuesta esperada.

## Why

_Explain why this context matters for safe execution._

Un cierre verde con datos falsos oculta que la capacidad no existe; el valor de specIR es que el grafo refleje el sistema real.

## When

_Describe when an agent should apply this pill._

En toda tarea de código, durante la implementación y la validación.

## Where

_Name the files, surfaces, or scope this pill applies to._

src/specir/, tests/ y tests/fixtures/.

## How

_Describe the correct way to apply this guidance._

Las pruebas corren contra un store SLDB de prueba real y contra fixtures que son aplicaciones o specs reales. Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo.

## How Not

_Describe the shortcut or failure mode to avoid._

No simular SLDB, el SDK de MCP ni una aplicación de fixture; no escribir pruebas que solo comparan con un literal inline; no marcar como hecho algo que solo está esbozado.

FILE:../../kimun-plugins/kimun-plugin-specir/packages/specir/onto/src/specir/onto.clj
(ns specir.onto
  "SpecIR Ring 1: what a software system is, as classes, relations and SHACL shapes.
   Written by hand (2026-12-17); it no longer compiles the Pydantic document models of
   sldb. A class names the thing (an API operation), not the document that records it
   (ApiOperationDoc): the document is a projection of the class. Each shape is one of
   specIR's compliance rules, so a SHACL report over a store answers whether the system
   meets its spec: conforms (TRUE), sh:Violation or sh:Warning (FALSE), no shape (UNKNOWN).
   The spec never repeats the code: what an extractor derives from code is `derivado`, and
   what a person declares on top of it is `declarado`, anchored to the docstring that
   implements it."
  {:iri "urn:kimun:pkg:specir:onto:" :how :declared :by "specir"}
  (:require [vocab.rdf :as rdf]
            [vocab.rdfs :as rdfs]
            [vocab.sh :as sh]
            [vocab.skos :as skos]
            [vocab.schema :as schema]
            [vocab.odrl :as odrl]))

;; ---------------------------------------------------------------------------
;; Classes: one per kind of thing in a system, grouped by layer

(rdf/type specir.onto/SpecElement rdfs/Class)
(rdfs/comment specir.onto/SpecElement "Anything the spec of a system talks about. Every specIR class specializes it.")

;; Interface (IFML: view containers, view components, events, actions, navigation flows)
(rdf/type specir.onto/InterfaceScreen rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceScreen specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceScreen "A screen of the interface: an IFML view container reached by a route.")
(rdf/type specir.onto/InterfaceView rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceView specir.onto/InterfaceScreen)
(rdfs/comment specir.onto/InterfaceView "A view inside a screen that answers one question and offers one main action.")
(rdf/type specir.onto/InterfaceControl rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceControl specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceControl "Something a person uses on a screen: a button, a link, an input (an IFML event source).")
(skos/closeMatch specir.onto/InterfaceControl schema/WebPageElement)
(rdf/type specir.onto/InterfaceAction rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceAction specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceAction "What the interface does when a control is used: call the API or navigate (an IFML action).")
(rdf/type specir.onto/InterfaceField rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceField specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceField "A value the interface shows or sends.")
(rdf/type specir.onto/InterfaceState rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceState specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceState "A state of a view (loading, empty, error, filled).")
(rdf/type specir.onto/InterfaceMachine rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceMachine specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceMachine "A state machine shared by several views.")
(rdf/type specir.onto/InterfaceComponent rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceComponent specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceComponent "A reusable component of an interface library.")
(rdf/type specir.onto/InterfaceInstance rdfs/Class)
(rdfs/subClassOf specir.onto/InterfaceInstance specir.onto/SpecElement)
(rdfs/comment specir.onto/InterfaceInstance "One use of a library component on a screen or inside another instance.")

;; API
(rdf/type specir.onto/ApiOperation rdfs/Class)
(rdfs/subClassOf specir.onto/ApiOperation specir.onto/SpecElement)
(rdfs/comment specir.onto/ApiOperation "An operation the backend exposes: a method on a route.")
(skos/closeMatch specir.onto/ApiOperation schema/EntryPoint)
(rdf/type specir.onto/ApiField rdfs/Class)
(rdfs/subClassOf specir.onto/ApiField specir.onto/SpecElement)
(rdfs/comment specir.onto/ApiField "A field an API operation receives or returns.")

;; Backend and domain (UML: operations, classes, state machines; ODRL: policies)
(rdf/type specir.onto/Handler rdfs/Class)
(rdfs/subClassOf specir.onto/Handler specir.onto/SpecElement)
(rdfs/comment specir.onto/Handler "The backend code that receives an API operation.")
(rdf/type specir.onto/DomainOperation rdfs/Class)
(rdfs/subClassOf specir.onto/DomainOperation specir.onto/SpecElement)
(rdfs/comment specir.onto/DomainOperation "Something the domain does, independent of how it is reached (a UML operation).")
(rdf/type specir.onto/Capability rdfs/Class)
(rdfs/subClassOf specir.onto/Capability specir.onto/DomainOperation)
(rdfs/comment specir.onto/Capability "A domain operation the system promises to its users; a test accredits it.")
(rdf/type specir.onto/Policy rdfs/Class)
(rdfs/subClassOf specir.onto/Policy specir.onto/SpecElement)
(rdfs/comment specir.onto/Policy "A condition under which an operation or action may run; an access level is one.")
(skos/closeMatch specir.onto/Policy odrl/Policy)
(rdf/type specir.onto/State rdfs/Class)
(rdfs/subClassOf specir.onto/State specir.onto/SpecElement)
(rdfs/comment specir.onto/State "A state of a domain entity (a UML state machine state).")
(rdf/type specir.onto/DomainEntity rdfs/Class)
(rdfs/subClassOf specir.onto/DomainEntity specir.onto/SpecElement)
(rdfs/comment specir.onto/DomainEntity "A thing of the domain the system keeps (a UML class).")
(rdf/type specir.onto/EntityAttribute rdfs/Class)
(rdfs/subClassOf specir.onto/EntityAttribute specir.onto/SpecElement)
(rdfs/comment specir.onto/EntityAttribute "A field a domain entity declares.")

;; Data
(rdf/type specir.onto/Table rdfs/Class)
(rdfs/subClassOf specir.onto/Table specir.onto/SpecElement)
(rdfs/comment specir.onto/Table "A database table.")

;; Architecture and deployment (UML components and deployment)
(rdf/type specir.onto/Piece rdfs/Class)
(rdfs/subClassOf specir.onto/Piece specir.onto/SpecElement)
(rdfs/comment specir.onto/Piece "A package, service or module of the system.")
(skos/closeMatch specir.onto/Piece schema/SoftwareSourceCode)
(rdf/type specir.onto/Environment rdfs/Class)
(rdfs/subClassOf specir.onto/Environment specir.onto/SpecElement)
(rdfs/comment specir.onto/Environment "A place where pieces run.")

;; Acceptance
(rdf/type specir.onto/AcceptanceContract rdfs/Class)
(rdfs/subClassOf specir.onto/AcceptanceContract specir.onto/SpecElement)
(rdfs/comment specir.onto/AcceptanceContract "A contract that names the test accrediting a capability.")

;; Records of relations: an sldb RelationDoc carries the provenance of one edge
(rdf/type specir.onto/Link rdfs/Class)
(rdfs/comment specir.onto/Link "The record of one specIR relation between two elements, with its provenance (how it is known and whether someone confirmed it).")

;; ---------------------------------------------------------------------------
;; Relations between elements (the 24 specIR relation types of sldb, plus of-entity)

(relation belongs-to "A control, action, view, state or instance belongs to a screen, an instance or a machine (IFML containment). Each belongs to one." {:kind :object})
(relation navigates-to "The interface action leads to a screen or a view state (an IFML navigation flow)." {:kind :object})
(relation triggers "Using the control, or an event of the view state, starts the interface action." {:kind :object})
(relation invokes "The action calls the API operation, or the screen or instance reads it (IFML data binding)." {:kind :object})
(relation handled-by "The API operation is received by the handler. An operation has one handler." {:kind :object})
(relation executes "The handler runs the domain operation." {:kind :object})
(relation governed-by "The operation or action may run only as the policy allows." {:kind :object})
(relation transitions "The domain operation moves its entity into the state." {:kind :object})
(relation of-entity "The state or the attribute is one of the domain entity (UML: a state of its machine, a property of its class)." {:kind :object})
(relation writes "The domain operation changes the entity or the table. Only a domain operation writes." {:kind :object})
(relation has-attribute "The domain entity carries the attribute." {:kind :object})
(relation relates-to "A relational attribute of the entity points at the other entity." {:kind :object})
(relation persisted-in "The domain entity is stored in the table." {:kind :object})
(relation bound-to "The interface field shows or sends the API field." {:kind :object})
(relation field-of "The API field is part of what the API operation receives or returns." {:kind :object})
(relation accepted-by "The acceptance contract names the test that accredits the capability." {:kind :object})
(relation depends-on "The piece imports code of the other piece." {:kind :object})
(relation instance-of "The instance is a use of the library component. Each instance is of one component." {:kind :object})
(relation appears-in "The instance is shown in the view state." {:kind :object})
(relation uses-machine "The screen takes the states and transitions of the shared machine." {:kind :object})
(relation owned-by "The piece that provides what the action or operation needs. Each has one owner." {:kind :object})
(relation covers "The action covers the capability." {:kind :object})
(relation concerns "The screen is about the domain entity." {:kind :object})
(relation deploys "The environment runs the piece." {:kind :object})
(relation activates "The environment's account has the piece active." {:kind :object})

;; Properties
(relation method "The HTTP method of an API operation." {:kind :property})
(relation route "The route of an API operation or a screen." {:kind :property})
(relation order "The order in which a policy is evaluated, when policies form a chain." {:kind :property})
(relation question "The question a view answers." {:kind :property})
(relation main-action "The main action a view offers." {:kind :property})
(relation link-of "The relation a Link records, by its specIR name (e.g. handled_by)." {:kind :property})
(relation origen "How it is known (IR05 D1-A): observado, derivado (from code by a rule), inferido or declarado (by a person, above the code)." {:kind :property})
(relation verificacion "Whether someone confirmed it (IR05 D1-B): sin_verificar, verificado or refutado." {:kind :property})

;; ---------------------------------------------------------------------------
;; Compliance: specIR's rules as SHACL shapes (error -> sh:Violation, alert -> sh:Warning)

(sh/NodeShape specir.onto/ControlBelongsToAScreen
  {sh/targetClass specir.onto/InterfaceControl
   sh/message "A control is shown on a screen or inside an instance."
   sh/property [{sh/path specir.onto/belongs-to sh/minCount 1 sh/maxCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/ControlTriggersAnAction
  {sh/targetClass specir.onto/InterfaceControl
   sh/message "Using a control starts an interface action."
   sh/property [{sh/path specir.onto/triggers sh/minCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/ActionHasAnEffect
  {sh/targetClass specir.onto/InterfaceAction
   sh/message "An interface action calls an API operation, navigates, or names the piece that has to provide it."
   sh/property [{sh/path {sh/alternativePath [specir.onto/invokes specir.onto/navigates-to specir.onto/owned-by]}
                 sh/minCount 1}]})

(sh/NodeShape specir.onto/ApiOperationIsHandled
  {sh/targetClass specir.onto/ApiOperation
   sh/message "An API operation is received by exactly one handler."
   sh/property [{sh/path specir.onto/handled-by sh/minCount 1 sh/maxCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/HandlerExecutesAnOperation
  {sh/targetClass specir.onto/Handler
   sh/message "A handler runs a domain operation."
   sh/property [{sh/path specir.onto/executes sh/minCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/InterfaceFieldIsServed
  {sh/targetClass specir.onto/InterfaceField
   sh/message "An interface field is bound to an API field; otherwise nothing serves it."
   sh/property [{sh/path specir.onto/bound-to sh/minCount 1}]})

(sh/NodeShape specir.onto/EntityIsPersisted
  {sh/targetClass specir.onto/DomainEntity
   sh/message "A domain entity is stored in a table."
   sh/property [{sh/path specir.onto/persisted-in sh/minCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/EntityHasAttributes
  {sh/targetClass specir.onto/DomainEntity
   sh/message "A domain entity declares its attributes."
   sh/property [{sh/path specir.onto/has-attribute sh/minCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/PolicyReachesTheInterface
  {sh/targetClass specir.onto/Policy
   sh/severity sh/Warning
   sh/message "A policy governs something, or has an order in a chain of policies."
   sh/or [specir.onto/PolicyHasAnOrder specir.onto/PolicyGovernsSomething]})

(sh/NodeShape specir.onto/PolicyHasAnOrder
  {sh/message "The policy has an order in a chain of policies."
   sh/property [{sh/path specir.onto/order sh/minCount 1}]})

(sh/NodeShape specir.onto/PolicyGovernsSomething
  {sh/message "Some operation or action is governed by the policy."
   sh/property [{sh/path {sh/inversePath specir.onto/governed-by} sh/minCount 1}]})

(sh/NodeShape specir.onto/CapabilityHasAnAcceptanceTest
  {sh/targetClass specir.onto/Capability
   sh/message "A capability names the acceptance contract whose test accredits it."
   sh/property [{sh/path specir.onto/accepted-by sh/minCount 1}]})

(sh/NodeShape specir.onto/InstanceIsOfAComponent
  {sh/targetClass specir.onto/InterfaceInstance
   sh/message "An instance is a use of exactly one library component."
   sh/property [{sh/path specir.onto/instance-of sh/minCount 1 sh/maxCount 1}]})

(sh/NodeShape specir.onto/ViewSaysWhatItAnswers
  {sh/targetClass specir.onto/InterfaceView
   sh/message "A view says the question it answers and its main action."
   sh/property [{sh/path specir.onto/question sh/minCount 1 sh/severity sh/Warning}
                {sh/path specir.onto/main-action sh/minCount 1 sh/severity sh/Warning}]})

(sh/NodeShape specir.onto/LinkCarriesItsProvenance
  {sh/targetClass specir.onto/Link
   sh/message "Every relation says how it is known and whether someone confirmed it."
   sh/property [{sh/path specir.onto/origen sh/minCount 1 sh/maxCount 1
                 sh/in ["observado" "derivado" "inferido" "declarado"]}
                {sh/path specir.onto/verificacion sh/minCount 1 sh/maxCount 1
                 sh/in ["sin_verificar" "verificado" "refutado"]}]})

FILE:../../kimun-plugins/kimun-plugin-specir/packages/specir/onto/pkg.edn
{:id specir/onto, :ring 1, :version "0.2.0", :iri "urn:kimun:pkg:specir:onto:", :entry "src/specir/onto.clj", :default-prefix "specir", :governance {:lint {:rings? true :docstrings? true}, :lean {:required? true, :project "formal/lean", :modules ["Specir/Trace.lean"]}}, :requires #:vocab{rdf "1.0.0", rdfs "1.0.0", sh "1.0.0", skos "1.0.0", schema "1.0.0", odrl "1.0.0"}, :provides {:ontologies [specir.onto], :shapes [specir.onto/ControlBelongsToAScreen specir.onto/ControlTriggersAnAction specir.onto/ActionHasAnEffect specir.onto/ApiOperationIsHandled specir.onto/HandlerExecutesAnOperation specir.onto/InterfaceFieldIsServed specir.onto/EntityIsPersisted specir.onto/EntityHasAttributes specir.onto/PolicyReachesTheInterface specir.onto/PolicyHasAnOrder specir.onto/PolicyGovernsSomething specir.onto/CapabilityHasAnAcceptanceTest specir.onto/InstanceIsOfAComponent specir.onto/ViewSaysWhatItAnswers specir.onto/LinkCarriesItsProvenance]}, :sha256 "67857a9f85b9fde0a45dd90c08fceb33b484d0bde1477fae8a3371e511f7886a"}

FILE:../../kimun-plugins/kimun-plugin-specir/tests/test_plugin.py
"""End-to-end tests for `kimun-plugin-specir`: the commands over declared facts, and the
spec verdict (SHACL) over an sldb store read by `specir/readers`."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PACKAGES = REPO_ROOT / "packages" / "specir"
BLOG_STORE = REPO_ROOT / "tests" / "fixtures" / "blog-store"


def _kimun_bin() -> str | None:
    """`$KIMUN_BIN`, else `~/.local/bin/kimun`, else `kimun` on the PATH."""
    env = os.environ.get("KIMUN_BIN")
    if env and Path(env).is_file():
        return env
    local = Path.home() / ".local" / "bin" / "kimun"
    if local.is_file():
        return str(local)
    return shutil.which("kimun")


needs_kimun = pytest.mark.skipif(_kimun_bin() is None, reason="kimun binary not installed")


def _kimun(cwd: Path, *args: str) -> dict:
    """Runs kimun in `cwd` and answers its JSON envelope (any exit code)."""
    proc = subprocess.run(
        [_kimun_bin(), *args, "--format", "json"],
        cwd=str(cwd),
        env={**os.environ, "KIMUN_NO_RESIDENT": "1"},
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout
    start = out.find("{")
    assert start >= 0, f"kimun {' '.join(args)} answered no JSON ({proc.returncode}):\n{out}\n{proc.stderr}"
    return json.loads(out[start:])


def _ok(cwd: Path, *args: str) -> dict:
    env = _kimun(cwd, *args)
    assert env["ok"] is True, json.dumps(env.get("error"), indent=1)
    return env["data"]


def _lock(proj: Path, *ids: str) -> None:
    (proj / "kimun.lock.edn").write_text(
        "[\n" + "\n".join(f' {{:id specir/{i} :path "{PACKAGES / i}"}}' for i in ids) + "\n]\n",
        encoding="utf-8",
    )


def _declared_workspace(tmp_path: Path, name: str, domain_clj: str) -> Path:
    proj = tmp_path / name
    (proj / "kimun").mkdir(parents=True)
    _lock(proj, "onto", "views", "cli")
    (proj / "kimun" / "domain.clj").write_text(domain_clj, encoding="utf-8")
    return proj


def _store_workspace(tmp_path: Path) -> Path:
    """A copy of the blog sldb store under git (readers read git's file list)."""
    proj = tmp_path / "blog"
    shutil.copytree(BLOG_STORE, proj)
    _lock(proj, "onto", "readers", "views", "cli")
    _commit(proj)
    return proj


def _commit(proj: Path) -> None:
    git = ["git", "-c", "user.email=test@example.invalid", "-c", "user.name=test"]
    if not (proj / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=proj, check=True)
    subprocess.run(["git", "add", "-A"], cwd=proj, check=True)
    subprocess.run([*git, "commit", "-qm", "store", "--allow-empty"], cwd=proj, check=True)


def _shape_findings(proj: Path) -> list[dict]:
    """The `shapes` findings of `kimun doctor`; fails when SHACL could not run."""
    env = _kimun(proj, "doctor")
    data = env.get("data") or env["error"]["data"]
    found = [f for items in data["by-severity"].values() for f in items if f["category"] == "shapes"]
    engine = [f for f in found if f["code"] == "shapes/engine-error"]
    assert not engine, f"SHACL did not run (set KIMUN_BIN to a kimun with its semantic adapter): {engine}"
    return found


@needs_kimun
def test_commands_over_declared_facts(tmp_path: Path) -> None:
    proj = _declared_workspace(
        tmp_path,
        "clean",
        "(ns app.specir (:require [specir.onto :as s] [vocab.rdf :as rdf]))\n"
        "(rdf/type btn-save specir.onto/InterfaceControl)\n"
        "(rdf/type act-save specir.onto/InterfaceAction)\n"
        "(rdf/type api-save specir.onto/ApiOperation)\n"
        "(rdf/type hdl-save specir.onto/Handler)\n"
        "(rdf/type op-save specir.onto/DomainOperation)\n"
        "(rdf/type ent-order specir.onto/DomainEntity)\n"
        "(rdf/type tbl-orders specir.onto/Table)\n"
        "(rdf/type cap-save specir.onto/Capability)\n"
        "(s/triggers btn-save act-save)\n"
        "(s/invokes act-save api-save)\n"
        "(s/handled-by api-save hdl-save)\n"
        "(s/executes hdl-save op-save)\n"
        "(s/writes op-save ent-order)\n"
        "(s/persisted-in ent-order tbl-orders)\n"
        "(s/accepted-by cap-save test-save)\n",
    )

    chk = _ok(proj, "pkg", "check")
    assert chk["by-origin"]["locked"] == 3
    assert chk["findings"] == []

    caps = _ok(proj, "specir", "capabilities", "--memory")
    assert caps["capabilities"] == [{"id": "cap-save", "accepted-by": ["test-save"]}]

    tr = _ok(proj, "specir", "trace", "invokes", "--memory")
    assert tr["edges"] == [{"relation": "specir.onto/invokes", "from": "act-save", "to": "api-save"}]

    imp = _ok(proj, "specir", "impact", "api-save", "--memory")
    assert {"hdl-save", "tbl-orders", "btn-save"} <= set(imp["impacted-terms"])

    assert _ok(proj, "specir", "add", "Capability", "cap-login", "--memory")["added"] is True
    assert _ok(proj, "specir", "link", "accepted-by", "cap-login", "test-login", "--memory")["added"] is True
    caps_after = _ok(proj, "specir", "capabilities", "--memory")
    assert {"id": "cap-login", "accepted-by": ["test-login"]} in caps_after["capabilities"]


@needs_kimun
def test_readers_bring_an_sldb_store_with_one_identity(tmp_path: Path) -> None:
    proj = _store_workspace(tmp_path)
    read = _ok(proj, "declare", "read")
    assert read["reading-errors"] == []
    props = read["read-propositions"]

    def edges(r: str) -> set[tuple[str, str]]:
        return {(p["a"]["term"], p["b"]["term"]) for p in props if p["r"] == f"specir.onto/{r}"}

    types = {(p["a"]["term"], p["b"]["term"]) for p in props if p["r"] == "vocab.rdf/type"}
    # store.yaml types the element by its sldb name; the RelationDoc joins the same names
    assert ("api-post-posts-id-publish", "specir.onto/ApiOperation") in types
    assert ("handler-postviewset-publish", "specir.onto/Handler") in types
    assert edges("handled-by") == {("api-post-posts-id-publish", "handler-postviewset-publish")}
    # each relation keeps its provenance on a Link record
    links = {a for a, b in types if b == "specir.onto/Link"}
    assert len(links) == 6
    # documents that are not elements (no `origen`) bring nothing
    assert all(p["a"].get("term", "").startswith(("api-", "handler-", "op-", "policy-", "table-", "control-", "action-", "edge-"))
               for p in props)

    imp = _ok(proj, "specir", "impact", "api-post-posts-id-publish")
    assert {"control-frontend-src-publishbutton-publishbutton-button-onclick", "table-posts", "policy-can-publish"} <= set(
        imp["impacted-terms"]
    )


@needs_kimun
def test_spec_verdict_over_an_sldb_store(tmp_path: Path) -> None:
    proj = _store_workspace(tmp_path)

    # The blog store meets the spec: only an alert (the control's screen is not in the fixture)
    found = _shape_findings(proj)
    assert [f["code"] for f in found] == ["shapes/Warning"]
    assert found[0]["doc"] == "control-frontend-src-publishbutton-publishbutton-button-onclick"

    # One fact judged against the spec's context: covered by a shape and holding
    value = _ok(
        proj,
        "eval",
        '(let [p (first (q {:r "specir.onto/handled-by"}))] (:value (operational-value (:id p) {:context "specir.onto"})))',
    )["value"]
    assert value == "true"

    # An action with no effect and a relation with invented provenance break it
    extracted = proj / "specir" / "extracted"
    (extracted / "action-orphan.md").write_text(
        "---\norigen: declarado\nverificacion: sin_verificar\n---\n\n# Orphan action\n", encoding="utf-8"
    )
    (extracted / "edge-guessed.md").write_text(
        "---\nsource_id: InterfaceControlDoc:control-frontend-src-publishbutton-publishbutton-button-onclick\n"
        "target_id: InterfaceActionDoc:action-orphan\nrelation_type: triggers\nattributes:\n  origen: adivinado\n---\n",
        encoding="utf-8",
    )
    store = proj / ".sldb" / "store.yaml"
    text = store.read_text(encoding="utf-8")
    text = text.replace("- model: InterfaceActionDoc\n  paths:\n", "- model: InterfaceActionDoc\n  paths:\n  - specir/extracted/action-orphan.md\n")
    text = text.replace("- model: RelationDoc\n  paths:\n", "- model: RelationDoc\n  paths:\n  - specir/extracted/edge-guessed.md\n")
    store.write_text(text, encoding="utf-8")
    _commit(proj)

    violations = {(f["doc"], f["detail"].split("(")[-1].rstrip(")")) for f in _shape_findings(proj) if f["code"] == "shapes/Violation"}
    assert violations == {
        ("action-orphan", "specir.onto/ActionHasAnEffect"),
        ("edge-guessed", "specir.onto/LinkCarriesItsProvenance"),
    }


@needs_kimun
def test_readers_take_a_spec_kept_outside_the_specir_folder(tmp_path: Path) -> None:
    """The case of deskops: its spec is in `desk/spec/`, its states name their entity in a
    field, and most of its materializations are not acceptance contracts."""
    proj = _store_workspace(tmp_path)
    node = "---\norigen: declarado\nverificacion: sin_verificar\n{extra}---\n\n# {title}\n"
    documents = {
        "DomainEntityDoc": ("desk/spec/entity-task.md", node.format(extra="", title="Task")),
        "StateDoc": ("desk/spec/state-closed.md", node.format(extra="entity: DomainEntityDoc:entity-task\n", title="closed")),
        "EntityAttributeDoc": (
            "desk/spec/attribute-title.md",
            node.format(extra="entity: DomainEntityDoc:entity-task\n", title="title"),
        ),
        "MaterializationContractDoc": ("desk/materializations/m-1.md", "---\nid: m-1\n---\n\n# m 1\n"),
        "RelationDoc": (
            "desk/lifecycle/other.md",
            "---\nsource_id: TaskDoc:a\ntarget_id: TaskDoc:b\nrelation_type: depends_on\nattributes: {}\n---\n",
        ),
    }
    included = "".join(f"- model: {model}\n  paths:\n  - {path}\n" for model, (path, _) in documents.items())
    for path, text in documents.values():
        (proj / path).parent.mkdir(parents=True, exist_ok=True)
        (proj / path).write_text(text, encoding="utf-8")
    store = proj / ".sldb" / "store.yaml"
    store.write_text(store.read_text(encoding="utf-8").replace("include:\n", "include:\n" + included, 1), encoding="utf-8")
    _commit(proj)

    read = _ok(proj, "declare", "read")
    assert read["reading-errors"] == []
    facts = {(p["r"].split("/")[-1], p["a"]["term"], p["b"].get("term") if isinstance(p["b"], dict) else p["b"]) for p in read["read-propositions"]}
    assert ("of-entity", "state-closed", "entity-task") in facts
    assert ("of-entity", "attribute-title", "entity-task") in facts
    assert ("origen", "state-closed", "declarado") in facts
    assert not [f for f in facts if f[1] == "m-1"]
    assert ("depends-on", "a", "b") not in facts

FILE:instruccion
Cold-bundle de la tarea task-mc-m1f-implementado-exige-comprobacion: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

