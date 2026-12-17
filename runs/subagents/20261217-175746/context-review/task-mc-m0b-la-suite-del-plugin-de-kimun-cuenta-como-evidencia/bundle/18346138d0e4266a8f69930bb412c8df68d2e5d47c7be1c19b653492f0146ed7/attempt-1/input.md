FILE:desk/tasks/task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia.md
---
sldb:
  by: agent
  at: '2026-12-17T17:47:37Z'
  authority: generated
  via: save_document_payload
id: task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- tests/test_imports.py
depends_on: []
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-los-cambios-en-otros-repos-se-piden-por-su-desk
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/test_kimun_plugin_suite.py
pointers: []
task_type: task.code
phase: mc-f0
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0b la suite del plugin de kimun cuenta como evidencia

## Rationale

_Explain why this task exists or the business driver behind it._

El cierre de una tarea de código solo acepta como evidencia un test .py dentro de tests/ de este repo, y el plugin vive en otro. Sin un puente, ninguna tarea de M1 se puede cerrar.

## Goal

_Describe the concrete result this task must produce._

Un test de specIR corre la suite de kimun-plugin-specir y falla si ella falla.

## Scope

_State what is in scope and what is out of scope._

Un archivo nuevo, tests/test_kimun_plugin_suite.py. Fuera: cambiar la suite del plugin y cambiar deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._

Pasos: 1. Crear tests/test_kimun_plugin_suite.py con un solo test. Las rutas salen del archivo, no de la carpeta actual: PROJECTS = Path(__file__).resolve().parents[3] (la carpeta que contiene SLDB_1, kimun y kimun-plugins) y PLUGIN = PROJECTS / "kimun-plugins" / "kimun-plugin-specir". 2. kimun es Path(os.environ.get("KIMUN_BIN") or PROJECTS / "kimun" / "bin" / "kimun"). 3. Si PLUGIN o kimun no existe, pytest.skip con la ruta que falta, porque la CI de specIR no tiene ninguno de los dos. deskops se trae con pytest.importorskip("deskops.testing.foreign_suites") dentro del test, por lo mismo. 4. Llamar run_foreign_suite([sys.executable, "-m", "pytest", "-q", "tests/test_plugin.py"], cwd=PLUGIN, env={**os.environ, "KIMUN_BIN": str(kimun)}). El comando es una lista, no un texto. La función no devuelve nada: ella misma hace fallar el test si el comando no termina en 0, así que no se revisa su salida. 5. Quien ejecuta la tarea comprueba los dos casos malos y guarda ambas salidas en runs/repro/mc-m0b.log: agrega un test con assert False a tests/test_plugin.py del plugin, corre el test nuevo (debe fallar) y revierte ese archivo con git checkout; después lo corre con KIMUN_BIN=/no/existe (debe saltarse).

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
- PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py

## Done When

_Name the observable condition that makes the task complete._

El test pasa con la suite del plugin sana; runs/repro/mc-m0b.log muestra que falla con un test del plugin roto y que se salta nombrando la ruta si falta kimun; y el plugin queda sin cambios (git status limpio). Evidencia de cierre: el test, el commit y un MaterializationContractDoc hacia tests/test_kimun_plugin_suite.py, creado con deskops add materialization.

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
Cold-bundle de la tarea task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py
- PYTHONHASHSEED=0 python -m pytest -q tests/test_imports.py

