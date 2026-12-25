FILE:desk/tasks/task-mc-m1g-versiones-y-migraciones-de-un-elemento.md
---
sldb:
  by: agent
  at: '2026-12-17T20:19:59Z'
  authority: generated
  via: save_document_payload
id: task-mc-m1g-versiones-y-migraciones-de-un-elemento
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- docs/modelo/README.md
- docs/modelo/deskops.md
depends_on:
- task-mc-m1f-implementado-exige-comprobacion
pills:
- pill-guardrail-el-spec-no-repite-el-codigo
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files: []
pointers: []
task_type: task.code
phase: mc-f5
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1g versiones y migraciones de un elemento

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-12-17: hay que poder declarar que una función está en un lugar y va a migrar a otro, o documentar distintas versiones de una interfaz.

## Goal

_Describe the concrete result this task must produce._

El spec dice qué versión está vigente, cuál viene y qué reemplaza a qué.

## Scope

_State what is in scope and what is out of scope._

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, packages/specir/cli y tests/test_plugin.py. Fuera: hacer la migración del código.

## Implementation Path

_Outline the expected implementation route or affected surface._

Nada de esto existe todavía en kimun-plugin-specir: esta tarea lo escribe. La sintaxis de los pasos ya se comprobó aparte, así que se puede copiar tal cual. 1. En onto.clj, agregar [vocab.dcterms :as dcterms] al :require, y vocab/dcterms "1.0.0" al :requires de packages/specir/onto/pkg.edn. 2. No se declaran relaciones para versiones: se usan prov/wasRevisionOf (la nueva a la vieja) y dcterms/isReplacedBy (la que se va a la que la sustituye), que ya existen. 3. Una migración abierta es un elemento con isReplacedBy hacia uno que está por-implementar. 4. Relación nueva retirement-reason {:kind :property}. 5. Formas con nombre, sin targetClass: IsNotRetired (spec-status con sh/in [por-implementar implementado]), HasAReplacement (dcterms/isReplacedBy con sh/minCount 1), HasARetirementReason (retirement-reason con sh/minCount 1), IsImplemented (spec-status con sh/minCount 1 y sh/in [implementado]) y ReplacementsAreImplemented (dcterms/isReplacedBy con sh/node specir.onto/IsImplemented). 6. Dos formas sobre SpecElement, Violation: RetiredElementSaysWhy con sh/or [IsNotRetired HasAReplacement HasARetirementReason], y ReplacementIsImplemented con sh/or [IsNotRetired ReplacementsAreImplemented]. Todos los nombres van con el prefijo specir.onto/. 7. En cli.clj, un comando (def-command specir migrations ...) copiado de capabilities: una consulta d-q que junta "vocab.dcterms/isReplacedBy" con spec-status igual a "specir.onto/por-implementar" en el reemplazo, y responde {:count n :migrations [{:from viejo :to nuevo}]}. No es una vista: kimun no tiene un comando para correr una vista. Al final, python3 scripts/refresh_manifests.py. El test nuevo usa _declared_workspace, _ok y _shape_findings, que ya existen en tests/test_plugin.py.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test, dos versiones de una InterfaceScreen conviven, kimun specir migrations las muestra, y retirar la vieja con la nueva por implementar sale como shapes/Violation en kimun doctor. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como repo-kimun-plugin-specir:<sha> (el id del registro del desk); (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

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

FILE:instruccion
Cold-bundle de la tarea task-mc-m1g-versiones-y-migraciones-de-un-elemento: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

