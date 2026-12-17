FILE:desk/tasks/task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo.md
---
sldb:
  by: agent
  at: '2026-12-17T14:36:00Z'
  authority: generated
  via: save_document_payload
id: task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo
status: draft
summary: ''
tags:
- system:specir
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/README.md
- tests/notations/test_ifml_notation.py
depends_on: []
pills:
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/ux/test_interface_models.py
pointers: []
task_type: task.debug
phase: mc-f0
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0a el test de modelos de interfaz carga solo

## Rationale

_Explain why this task exists or the business driver behind it._

La Validation de ui T1 es python -m pytest -q tests/ux/test_interface_models.py y falla al cargar: No module named extraction. El módulo vive en tests/extract y solo se encuentra si otro test lo agregó antes a sys.path. Sin esto T1 no se puede cerrar.

## Goal

_Describe the concrete result this task must produce._

tests/ux/test_interface_models.py pasa cuando se corre solo.

## Scope

_State what is in scope and what is out of scope._

Solo tests/ux/test_interface_models.py. Fuera: src/, los demás tests y cualquier cambio a lo que el test comprueba.

## Implementation Path

_Outline the expected implementation route or affected surface._

Después de los imports de pytest y sldb, agregar sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "extract")) antes de from extraction import rules_findings; extraction es el archivo tests/extract/extraction.py. Es el mismo patrón de tests/notations/test_ifml_notation.py:17. Antes del cambio, correr el comando de Validation y guardar su salida en runs/repro/mc-m0a.log: es la evidencia de deskops review record --kind reproduction.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/ux/test_interface_models.py

## Done When

_Name the observable condition that makes the task complete._

El comando de Validation pasa sin haber corrido otro test antes.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

