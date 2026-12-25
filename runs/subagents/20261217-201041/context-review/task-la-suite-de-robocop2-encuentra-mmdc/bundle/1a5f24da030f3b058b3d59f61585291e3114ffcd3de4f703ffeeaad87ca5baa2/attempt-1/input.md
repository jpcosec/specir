FILE:desk/tasks/task-la-suite-de-robocop2-encuentra-mmdc.md
---
sldb:
  by: agent
  at: '2026-12-17T20:08:22Z'
  authority: generated
  via: create_document
id: task-la-suite-de-robocop2-encuentra-mmdc
status: draft
summary: ''
tags:
- topic:ui-model
current_node: ritual-execution
history: []
references:
- tests/visual/test_renderers.py
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- desk/config.json
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# la suite de robocop2 encuentra mmdc

## Rationale

_Explain why this task exists or the business driver behind it._

31 de los 32 fallos de la suite completa (T7) son MermaidEngineUnavailable: mmdc está en robocop2, pero el comando de la suite no dice dónde.

## Goal

_Describe the concrete result this task must produce._

El comando integrate.suite de desk/config.json corre los tests de mermaid con el mmdc de robocop2.

## Scope

_State what is in scope and what is out of scope._

La clave integrate.suite de desk/config.json. Fuera: src/specir/visual/lint_mermaid.py, que ya acepta SPECIR_MMDC, e instalar nada en robocop2.

## Implementation Path

_Outline the expected implementation route or affected surface._

La salida está en runs/repro/ui-t7-mmdc.log. 1. En desk/config.json, en el texto que sigue a "sh", "-c", agregar SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc justo después de PYTHONPATH=$PWD/src, separado por espacios. Esa es la ruta que el propio script indica en su comentario de uso. 2. En robocop2, en /mnt/ssd/proyectos/SLDB_1/specir y con esa misma variable, correr los tests de Validation.

## Validation

_List the checks required before this task can close._

- en robocop2: PYTHONPATH=$PWD/src SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc ../.venv/bin/python -m pytest -q -p no:cacheprovider tests/visual/test_renderers.py tests/visual/test_lint_mermaid.py tests/visual/test_mermaid_engine_unavailable.py

## Done When

_Name the observable condition that makes the task complete._

Esos tests pasan en robocop2 con la variable, y el comando de desk/config.json la trae.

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

FILE:desk/config.json
{
  "integrate": {
    "remote_url": "https://github.com/jpcosec/specir.git",
    "branch": "main",
    "push_env": {
      "GIT_TERMINAL_PROMPT": "0",
      "GIT_CONFIG_COUNT": "3",
      "GIT_CONFIG_KEY_0": "credential.helper",
      "GIT_CONFIG_VALUE_0": "",
      "GIT_CONFIG_KEY_1": "credential.helper",
      "GIT_CONFIG_VALUE_1": "!f(){ echo username=jpcosec; echo \"password=$(gh auth token -u jpcosec)\"; }; f",
      "GIT_CONFIG_KEY_2": "credential.https://github.com.username",
      "GIT_CONFIG_VALUE_2": "jpcosec"
    },
    "suite": [
      "sh",
      "-c",
      "PYTHONPATH=$PWD/src SPECIR_WORKSPACE=/mnt/ssd/proyectos/SLDB_1 /mnt/ssd/proyectos/SLDB_1/.venv/bin/python -m pytest -q -n 4 -p no:cacheprovider tests"
    ],
    "suite_timeout": 5400,
    "tests_lock": "/dev/shm/sldb1-tests.lock"
  },
  "project_identity": "specir",
  "dispatch": {
    "project": "sldb-1",
    "workspace": "/mnt/ssd/proyectos/SLDB_1",
    "templates_dir": "/home/robocop/.scion/project-configs/sldb-1__b0899ed7/.scion/templates",
    "context_file": "/mnt/ssd/proyectos/SLDB_1/.bootstrap/ir-scion-context.json",
    "roles_root": "/mnt/ssd/proyectos/SLDB_1/deskops",
    "roles": {
      "executor": {
        "role": "deskops-executor",
        "harness": "claude",
        "model_alias": "medium",
        "harness_auth": "oauth-token",
        "env_config": "/mnt/ssd/proyectos/SLDB_1/.bootstrap/ir-scion-env.yaml"
      },
      "tester": {
        "role": "deskops-tester",
        "harness": "pi",
        "model_alias": "medium",
        "harness_auth": "api-key",
        "env_config": "/mnt/ssd/proyectos/SLDB_1/.bootstrap/pi-scion-env.yaml"
      }
    }
  },
  "queue_jobs": {
    "integrate": {
      "run": [
        "deskops",
        "integrate",
        "--task-from-env",
        "--root",
        "."
      ],
      "timeout": 7200
    },
    "dispatch-executor": {
      "run": [
        "sh",
        "-c",
        "deskops dispatch start executor --task \"$DESKOPS_TASK_ID\" --root \"$DESKOPS_ROOT\""
      ],
      "timeout": 600,
      "retry_exit_codes": [
        3
      ]
    },
    "dispatch-tester": {
      "run": [
        "sh",
        "-c",
        "deskops dispatch start tester --task \"$DESKOPS_TASK_ID\" --root \"$DESKOPS_ROOT\""
      ],
      "timeout": 600,
      "retry_exit_codes": [
        3
      ]
    },
    "dispatch-reap": {
      "run": [
        "sh",
        "-c",
        "deskops dispatch reap --task \"$DESKOPS_TASK_ID\" --root \"$DESKOPS_ROOT\""
      ],
      "timeout": 600
    }
  },
  "queue_min_available_gb": 8,
  "queue_max_psi_avg60": 10,
  "versions": {
    "desk_format": "1.0.0",
    "model_version": "1.0.0"
  },
  "sandbox": {
    "enabled": false,
    "sandbox_root": ".tmp/deskops-sandbox"
  }
}

FILE:instruccion
Cold-bundle de la tarea task-la-suite-de-robocop2-encuentra-mmdc: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- en robocop2: PYTHONPATH=$PWD/src SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc ../.venv/bin/python -m pytest -q -p no:cacheprovider tests/visual/test_renderers.py tests/visual/test_lint_mermaid.py tests/visual/test_mermaid_engine_unavailable.py

