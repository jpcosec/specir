FILE:desk/tasks/task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa.md
---
sldb:
  by: agent
  at: '2026-12-17T14:26:09Z'
  authority: generated
  via: create_document
id: task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa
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
- task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios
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
phase: mc-f3
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M1e un elemento se ancla al docstring que lo implementa

## Rationale

_Explain why this task exists or the business driver behind it._

Regla de JP: el spec se ancla al docstring. Si el docstring cambia, el código cambió lo que dice de sí mismo y hay que volver a mirar.

## Goal

_Describe the concrete result this task must produce._

Se sabe qué elementos del spec están anclados y cuáles dejaron de estar verificados.

## Scope

_State what is in scope and what is out of scope._

packages/specir/onto, tests y fixture del plugin. Fuera: cambiar el estado solo porque el ancla cambió, y buscar a dónde se fue una función renombrada.

## Implementation Path

_Outline the expected implementation route or affected surface._

Declarar implemented-by, del elemento a (at "ruta.py" {:docstring "Clase.metodo"}), y verified-at, del elemento al commit en que se comprobó. La comparación no se programa: la da kimun declare anchors --since <commit>, con anchored si no cambió, mutated si cambió el docstring y missing si no está. Un elemento está verificado si todas sus anclas están anchored desde su verified-at. Agregar al fixture blog-store el views.py mínimo con PostViewSet.publish y su docstring. Si un comando del plugin no puede llamar a la lectura de anclas, no rodearlo con un script: dejar el comando de kimun documentado en el README del plugin y pedirlo por el inbox de kimun.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test con un repo git temporal: cambiar el cuerpo deja el elemento verificado; cambiar el docstring o renombrar la función lo deja sin verificar; y en ninguno de los casos se escribe un archivo. Al cerrar: commit en el plugin citado como kimun-plugin-specir:<sha>, tests/test_kimun_plugin_suite.py como evidencia de tests y una materialización hacia el archivo de test del plugin.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

