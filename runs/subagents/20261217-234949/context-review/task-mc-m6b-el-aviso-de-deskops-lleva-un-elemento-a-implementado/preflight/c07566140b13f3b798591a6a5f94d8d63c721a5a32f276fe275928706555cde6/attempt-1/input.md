FILE:desk/tasks/task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado.md
---
sldb:
  by: agent
  at: '2026-12-17T23:49:48Z'
  authority: generated
  via: save_document_payload
id: task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6b el aviso de deskops lleva un elemento a implementado

## Rationale

_Explain why this task exists or the business driver behind it._

El contrato del aviso ya está acordado con deskops, que programa su lado. Falta probar que una nota implementa: <id>, atendida con el pill, lleva el elemento a implementado si cumple y lo deja abierto si no cumple.

## Goal

_Describe the concrete result this task must produce._

Una prueba muestra el camino entero, desde la nota de deskops hasta el estado del elemento en kimun.

## Scope

_State what is in scope and what is out of scope._

tests/test_plugin.py de kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR). Fuera: el código de deskops que manda la nota y la guarda SHACL que se le pidió a kimun (nota 20261217-204624 en el inbox de kimun).

## Implementation Path

_Outline the expected implementation route or affected surface._

El procedimiento es el pill pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops; sus pasos van acá también, para que la tarea se entienda sola. Los helpers de tests/test_plugin.py ya existen: _declared_workspace(tmp_path, nombre, domain_clj) arma un proyecto kimun temporal con el paquete specir; _commit(proj) hace un commit git en él; _ok(proj, *args) corre el binario real de kimun con --format json y devuelve su data; _shape_findings(proj) devuelve los findings shapes/ de kimun doctor. El test de M1e (test_an_element_is_anchored_to_the_docstring_that_implements_it) es el modelo para declarar un ancla y su Evidence. 1. Un test nuevo, test_a_deskops_notice_takes_an_element_to_implemented. Arma un proyecto con blog/views.py, que tiene la clase PostViewSet con los métodos publish y archive, cada uno con un docstring de una línea, y dos ApiOperation por-implementar con origen "declarado". op-ok: (s/implemented-by op-ok (at "blog/views.py" {:docstring "PostViewSet.publish"})) y (s/evidenced-by op-ok ev-1), donde ev-1 es una Evidence. op-bad: lo mismo con PostViewSet.archive, pero sin evidenced-by. Hace _commit y guarda su sha con git rev-parse HEAD. 2. Para cada una, los pasos del pill: kimun declare anchors --since <sha> (las dos dan anchored); escribir verified-at con el sha en el domain.clj y hacer _commit; kimun next <id> --advance --event implement; _shape_findings; si hay un shapes/Violation con doc igual al id, kimun next <id> --advance --event reopen. 3. Comprueba que kimun next op-ok da state specir.onto/implementado, y que kimun next op-bad da specir.onto/por-implementar después de una violación specir.onto/AnchorVerifiedIsProven sobre op-bad, que se lee en el detail del finding como en el test de M1c. El test no manda notas: la nota es el disparador, y lo que se prueba es lo que viene después. Aclaraciones: el sha del primer _commit hace de sha de la nota; --since usa ese sha y verified-at guarda ese mismo valor. op-bad recibe primero --event implement y después --event reopen. La sintaxis de domain.clj, de Evidence y de los findings (doc, detail) es la de los tests de M1c a M1e que ya están en tests/test_plugin.py. tests/test_kimun_plugin_suite.py no se edita: solo se corre.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- KIMUN_NO_RESIDENT=1 PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

Los dos comandos de Validation pasan; en el test nuevo op-ok termina en implementado y op-bad vuelve a por-implementar después de la violación AnchorVerifiedIsProven.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-mc-m6b-el-aviso-de-deskops-lleva-un-elemento-a-implementado: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

