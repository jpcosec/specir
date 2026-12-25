FILE:desk/tasks/task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa.md
---
sldb:
  by: agent
  at: '2026-12-17T19:30:36Z'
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

Todo el código va en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR y se edita directo. Se tocan packages/specir/onto, tests/test_plugin.py y README.md. Fuera: cambiar spec-status porque el ancla cambió (el estado no se mueve; lo que se pierde es la verificación), y buscar a dónde se fue una función renombrada.

## Implementation Path

_Outline the expected implementation route or affected surface._

Probado en un proyecto temporal el 2026-12-17: compila y da lo que dice Done When. 1. En onto.clj, dos relaciones: implemented-by, del elemento al código, {:kind :object}; y verified-at, del elemento al sha del commit en que se comprobó, {:kind :property}. Acá verified-at se declara a mano; quien lo escribirá solo es la comprobación de M6. 2. El ancla se escribe (s/implemented-by op-publish (at "blog/views.py" {:docstring "PostViewSet.publish"})). at es una función de kimun que ya existe: recibe la ruta y el localizador, y devuelve un nodo de ancla, que es un objeto válido para una relación :object. 3. La comparación no se programa: es kimun declare anchors --since SHA --format json. En su data.anchors, cada ancla trae status y other-ref, que es el término del elemento tal como se declaró (op-publish). Regla: el elemento está verificado si tiene al menos un ancla y todas dan anchored; mutated (cambió el docstring) y missing (ya no está) lo dejan sin verificar. Un elemento sin ninguna ancla no aparece en data.anchors y tampoco está verificado. El resultado no se guarda: se calcula cada vez. 4. El test crea con _declared_workspace un proyecto temporal con blog/views.py (clase PostViewSet, método publish con docstring de una línea) y lo guarda con _commit, que ya existe; ese commit es SHA. Después hace tres cambios, cada uno con su _commit, y mira status: cambiar el return da anchored; cambiar el docstring da mutated; renombrar el método da missing. 5. Documentar en el README ese comando y la regla. Un comando propio que lo junte todo no es parte de esta tarea. 6. python3 scripts/refresh_manifests.py.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

En un test con un repo git temporal: cambiar solo el cuerpo da anchored; cambiar el docstring da mutated; renombrar la función da missing; y git status del proyecto temporal queda limpio después de consultar. Evidencia de cierre: (a) tests, tests/test_kimun_plugin_suite.py de specIR, que corre la suite del plugin; (b) commit, citado en references como repo-kimun-plugin-specir:<sha> (el id del registro del desk; sin repo- el cierre no lo encuentra); (c) un MaterializationContractDoc (deskops add materialization) con target_identity kimun-plugin-specir:tests/test_plugin.py.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m1e-un-elemento-se-ancla-al-docstring-que-lo-implementa: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

