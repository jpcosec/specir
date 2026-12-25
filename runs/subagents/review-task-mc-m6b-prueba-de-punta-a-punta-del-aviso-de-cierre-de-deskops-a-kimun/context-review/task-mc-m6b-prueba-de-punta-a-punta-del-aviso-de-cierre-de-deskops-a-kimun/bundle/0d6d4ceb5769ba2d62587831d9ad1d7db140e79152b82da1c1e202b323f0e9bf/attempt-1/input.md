FILE:desk/tasks/task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T12:48:10Z'
  authority: generated
  via: create_document
id: task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m6-aviso-de-deskops-a-specir
- task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element
- tests/test_closeout_notice.py
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/test_closeout_notice_e2e.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6b prueba de punta a punta del aviso de cierre, de deskops a kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M6 (task-mc-m6-aviso-de-deskops-a-specir) pide una prueba de punta a punta (README del plan, M6). deskops integró su lado (5399fe4f3; su prueba es tests/aceptacion_impl/test_aviso_spec_al_cerrar.py) y specIR el suyo (M6a, 50f57009, specir closeout-notice). Falta probar los dos juntos con los CLIs reales: que la nota que deskops escribe al cerrar la lea specIR y termine en kimun.

## Goal

_Describe the concrete result this task must produce._

Un test de specIR cierra con el deskops real una tarea con spec:capability-x en un desk temporal. La nota que deskops deja en el inbox de un desk temporal de specIR la procesa specir closeout-notice, y kimun muestra verified-at y la evidencia de capability-x.

## Scope

_State what is in scope and what is out of scope._

specIR: tests/test_closeout_notice_e2e.py (nuevo). Fuera: cambiar deskops o closeout_notice.py; si algo no calza entre los dos lados, se reporta con la salida y la nota real, para acordarlo con deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. Armado, todo con CLIs reales en tmp_path, robando el armado de la prueba de aceptación de deskops (tests/aceptacion_impl/test_aviso_spec_al_cerrar.py y su conftest.py, en /home/jp/proyectos/SLDB_1/deskops):
   - Desk de origen: git init más deskops init, y un commit semilla con un test tests/test_cap.py.
   - Desk de destino specIR: git init, deskops init y commit. Se registra en el origen con deskops repo register specir <ruta>, como hace _specir_desk.
   - Proyecto kimun temporal bajo git con kimun/specir/spec.clj, que declara capability-x (rdf/type specir.onto/Capability) en specir.spec, como en tests/test_closeout_notice.py.
2. Flujo:
   - deskops add task con references [tests/test_cap.py, spec:capability-x] y la validación de ese test.
   - El revisor del ritual es lo único que no es real: se usa el mismo revisor falso que deskops usa en su prueba de aceptación (FAKE_PI de su conftest.py, un ejecutable pi/claude en PATH que imprime una revisión fija), y nada más se reemplaza. Con él, review preflight y review bundle, dispose accepted, advance dos veces, closeout verify y closeout commit --no-run --format json, como _close.
   - Se afirma spec_notice.ok true, y que hay una nota "cerrada: <task>" en el inbox del destino.
   - specir closeout-notice <nota> --project <kimun> --repo <name>=<origen>, donde <name> es el que la nota trae en commit (repo-<name>:<sha>). Se corre desde el destino.
3. Afirma:
   - sale con 0;
   - kimun declare read muestra (specir.onto/verified-at capability-x <sha del cierre>) y una evidencia con dcterms/identifier <name>:tests/test_cap.py@<sha>.
4. Skip si falta deskops o kimun en el entorno, como tests/test_migrate.py; nunca se fingen.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice_e2e.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación con deskops y kimun reales: una tarea cerrada en deskops deja en kimun verified-at y la evidencia de su elemento.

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
  at: '2026-12-18T08:44:45Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- system:specir
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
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
Cold-bundle de la tarea task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
