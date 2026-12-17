FILE:desk/tasks/task-mc-m0d-specir-install-respeta-la-ruta-del-modelo-de-deskops-que-el-store-ya-declara.md
---
sldb:
  by: agent
  at: '2026-12-17T18:36:43Z'
  authority: generated
  via: create_document
id: task-mc-m0d-specir-install-respeta-la-ruta-del-modelo-de-deskops-que-el-store-ya-declara
status: draft
summary: ''
tags:
- topic:modelo-coherente
- system:specir
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- src/specir/install.py
- tests/test_install.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0d specir install respeta la ruta del modelo de deskops que el store ya declara

## Rationale

_Explain why this task exists or the business driver behind it._

Lo reportó la sesión de deskops el 2026-12-17: su tarea C3 no puede instalar specIR en su store.

## Goal

_Describe the concrete result this task must produce._

python -m specir.install funciona en un store que declara MaterializationContractDoc con deskops.core.models o con deskops.models.

## Scope

_State what is in scope and what is out of scope._

src/specir/install.py y tests/test_install.py. Fuera: cambiar la ruta que declara un store, los demás modelos y sldb.

## Implementation Path

_Outline the expected implementation route or affected surface._

Causa, ya comprobada: SLDB_MODELS fija deskops.models:MaterializationContractDoc, que es una ruta vieja de la misma clase, y sldb rechaza un modelo ya declarado con otra ruta. Cambiar solo la constante rompe los stores que usan la vieja (al menos diez, entre ellos el de specIR). Pasos: 1. En SLDB_MODELS, usar deskops.core.models:MaterializationContractDoc, la ruta vigente. 2. En install(), si el store ya declara MaterializationContractDoc con deskops.models:MaterializationContractDoc, reemplazar esa referencia en la declaración del paquete por la del store antes de llamar a install_package. La declaración del store se lee con sldb.api.load_store_declaration. Cualquier otra ruta sigue siendo un conflicto: puede ser otra clase. 3. En tests/test_install.py, un test por cada una de las dos rutas, que instala en un store que ya la declara y comprueba que la ruta no cambió. La reproducción está en runs/repro/instalar-ruta-vieja.log.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/test_install.py tests/test_package_declaration.py

## Done When

_Name the observable condition that makes the task complete._

Las dos rutas se instalan sin conflicto y el store conserva la que tenía.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m0d-specir-install-respeta-la-ruta-del-modelo-de-deskops-que-el-store-ya-declara: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

