FILE:desk/tasks/task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa.md
---
sldb:
  by: agent
  at: '2026-12-17T14:47:21Z'
  authority: generated
  via: save_document_payload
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

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, tests/test_plugin.py, tests/fixtures/blog-store y README.md. Fuera: cambiar spec-status porque el ancla cambió (el estado no se mueve; lo que se pierde es la verificación), y buscar a dónde se fue una función renombrada.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. En onto.clj: implemented-by, de un elemento a (at "ruta.py" {:docstring "Clase.metodo"}), y verified-at, de un elemento al sha del commit en que se comprobó. 2. La comparación no se programa: es kimun declare anchors --since <verified-at>. Regla: el elemento está verificado si todas sus anclas dan anchored; mutated (cambió el docstring) y missing (ya no está) lo dejan sin verificar, igual que no tener ninguna ancla. El resultado no se guarda: se calcula cada vez. 3. Agregar a blog-store un blog/views.py con PostViewSet.publish y su docstring. 4. Documentar en el README ese comando y cómo leerlo. Un comando propio que lo junte todo no es parte de esta tarea: si hace falta, se pide por el inbox de kimun.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test con un repo git temporal: cambiar solo el cuerpo da anchored; cambiar el docstring da mutated; renombrar la función da missing; y las declaraciones del proyecto quedan iguales después de consultar. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como kimun-plugin-specir:<sha>; (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

