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

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0b-la-suite-del-plugin-de-kimun-cuenta-como-evidencia: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

