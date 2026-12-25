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

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
