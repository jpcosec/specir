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

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1f-implementado-exige-comprobacion: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

