FILE:desk/tasks/task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado.md
---
sldb:
  by: agent
  at: '2026-12-17T23:49:48Z'
  authority: generated
  via: save_document_payload
id: task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6b el aviso de deskops lleva un elemento a implementado

## Rationale

_Explain why this task exists or the business driver behind it._

El contrato del aviso ya está acordado con deskops, que programa su lado. Falta probar que una nota implementa: <id>, atendida con el pill, lleva el elemento a implementado si cumple y lo deja abierto si no cumple.

## Goal

_Describe the concrete result this task must produce._

Una prueba muestra el camino entero, desde la nota de deskops hasta el estado del elemento en kimun.

## Scope

_State what is in scope and what is out of scope._

tests/test_plugin.py de kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR). Fuera: el código de deskops que manda la nota y la guarda SHACL que se le pidió a kimun (nota 20261217-204624 en el inbox de kimun).

## Implementation Path

_Outline the expected implementation route or affected surface._

El procedimiento es el pill pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops; sus pasos van acá también, para que la tarea se entienda sola. Los helpers de tests/test_plugin.py ya existen: _declared_workspace(tmp_path, nombre, domain_clj) arma un proyecto kimun temporal con el paquete specir; _commit(proj) hace un commit git en él; _ok(proj, *args) corre el binario real de kimun con --format json y devuelve su data; _shape_findings(proj) devuelve los findings shapes/ de kimun doctor. El test de M1e (test_an_element_is_anchored_to_the_docstring_that_implements_it) es el modelo para declarar un ancla y su Evidence. 1. Un test nuevo, test_a_deskops_notice_takes_an_element_to_implemented. Arma un proyecto con blog/views.py, que tiene la clase PostViewSet con los métodos publish y archive, cada uno con un docstring de una línea, y dos ApiOperation por-implementar con origen "declarado". op-ok: (s/implemented-by op-ok (at "blog/views.py" {:docstring "PostViewSet.publish"})) y (s/evidenced-by op-ok ev-1), donde ev-1 es una Evidence. op-bad: lo mismo con PostViewSet.archive, pero sin evidenced-by. Hace _commit y guarda su sha con git rev-parse HEAD. 2. Para cada una, los pasos del pill: kimun declare anchors --since <sha> (las dos dan anchored); escribir verified-at con el sha en el domain.clj y hacer _commit; kimun next <id> --advance --event implement; _shape_findings; si hay un shapes/Violation con doc igual al id, kimun next <id> --advance --event reopen. 3. Comprueba que kimun next op-ok da state specir.onto/implementado, y que kimun next op-bad da specir.onto/por-implementar después de una violación specir.onto/AnchorVerifiedIsProven sobre op-bad, que se lee en el detail del finding como en el test de M1c. El test no manda notas: la nota es el disparador, y lo que se prueba es lo que viene después. Aclaraciones: el sha del primer _commit hace de sha de la nota; --since usa ese sha y verified-at guarda ese mismo valor. op-bad recibe primero --event implement y después --event reopen. La sintaxis de domain.clj, de Evidence y de los findings (doc, detail) es la de los tests de M1c a M1e que ya están en tests/test_plugin.py. tests/test_kimun_plugin_suite.py no se edita: solo se corre.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- KIMUN_NO_RESIDENT=1 PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

Los dos comandos de Validation pasan; en el test nuevo op-ok termina en implementado y op-bad vuelve a por-implementar después de la violación AnchorVerifiedIsProven.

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

FILE:desk/contexts/pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops.md
---
sldb:
  by: agent
  at: '2026-12-17T23:48:30Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops
status: active
summary: 'Qué hacer con una nota ''implementa: <id>'' que deskops deja en el inbox
  de specIR al cerrar una tarea.'
# e.g., language:python, library:pydantic
tags:
- topic:modelo-coherente
pointers:
- doc:TaskAggregateDoc:task-mc-m6-aviso-de-deskops-a-specir
---

# pill-procedimiento atender un aviso implementa de deskops

## What

_Define the context or guardrail this pill carries._

El procedimiento con que specIR atiende el aviso de M6: comprobar si cada elemento nombrado cumple la forma de verificarse de su clase y, si cumple, pasarlo a implementado.

## Why

_Explain why this context matters for safe execution._

El contrato acordado con deskops (task-mc-m6-aviso-de-deskops-a-specir, references) deja la comprobación del lado de specIR, y la hace el motor de kimun: no hay código nuestro que la repita.

## When

_Describe when an agent should apply this pill._

Al triar el inbox de specIR y encontrar una nota con título 'implementa: <id>'.

## Where

_Name the files, surfaces, or scope this pill applies to._

En el proyecto de kimun que tiene el spec del sistema que implementa la tarea; el binario es /home/jp/proyectos/kimun/bin/kimun con KIMUN_NO_RESIDENT=1.

## How

_Describe the correct way to apply this guidance._

1. Por cada elemento de la nota: kimun declare anchors --since <verified-at anterior del elemento, o el sha de la nota si no tiene> --format json; si alguna de sus anclas (other-ref = el id) da mutated o missing, no se avanza y se salta al paso 5. 2. Escribir (s/verified-at <id> "<sha de la nota>") y correr kimun next <id> --advance --event implement. 3. kimun doctor --format json y buscar en sus findings un code shapes/Violation cuyo doc sea el id. Las formas de M1f solo miran elementos implementados, por eso el doctor va después de avanzar. 4. Si hay violación: kimun next <id> --advance --event reopen, que lo devuelve a por-implementar y deja el intento en la historia. 5. Si no quedó implementado: contestar a deskops con deskops message send --to deskops --kind alert, nombrando la tarea, el elemento y lo que falló, tal cual lo dijo kimun. 6. deskops message ack de la nota, con el resultado como motivo. Cuando kimun tenga la guarda pedida en su inbox (nota 20261217-204624), los pasos 3 y 4 se reemplazan por la negativa de kimun next.

## How Not

_Describe the shortcut or failure mode to avoid._

No marcar implementado a mano escribiendo spec-status, ni repetir en Datalog o en Python lo que exigen las formas SHACL. No deshacer el cierre de la tarea en deskops si la comprobación falla: se contesta y se deja abierto el elemento.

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

FILE:instruccion
Cold-bundle de la tarea task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- KIMUN_NO_RESIDENT=1 PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

