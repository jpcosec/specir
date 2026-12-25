FILE:desk/tasks/task-specir-usa-la-direccion-canonica-de-sldb.md
---
sldb:
  by: agent
  at: '2026-12-18T00:02:01Z'
  authority: generated
  via: save_document_payload
id: task-specir-usa-la-direccion-canonica-de-sldb
status: draft
summary: ''
tags:
- system:sldb
current_node: ritual-execution
history: []
references:
- desk/drawer/plans/modelo-coherente/decisiones.md
- 'sldb main 94ac26165: AD07 trae address en toda salida JSON con export_id (docs
  select, MCP, /document, store_changes, views run); AD08 sldb edges canonicalize
  [--apply] reescribe source_id/target_id. AD09 retira export_id cuando specIR y deskops
  migren.'
- 'deskops be37e55ca: task-deskops2-lee-y-escribe-direcciones-canonicas-de-sldb-ad08-para-que-sldb-pueda-integrar-ad09;
  cierran juntas y deskops avisa a sldb'
depends_on: []
pills:
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-pruebas-por-nivel
files:
- src/specir/impact.py
- src/specir/install.py
- src/specir/extract/routes.py
- src/specir/extract/django_drf.py
- src/specir/extract/plan.py
- src/specir/extract/control_check.py
- src/specir/extract/openapi.py
- src/specir/extract/dependencies.py
- src/specir/ux/dictionary.py
- src/specir/ux/matrix.py
- src/specir/mcp_extension.py
- kimun-plugin-specir:packages/specir/readers/src/specir/readers.clj
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# specir usa la direccion canonica de sldb

## Rationale

_Explain why this task exists or the business driver behind it._

sldb 0.1.17 cambia la forma de nombrar un documento de Modelo:nombre a st/Modelo/nombre, y en su paso AD09 la forma vieja pasa a ser un error. specIR deja sldb recién en M7, después de AD09, así que necesita este mantenimiento para no romperse antes. No agrega nada nuevo a sldb. sldb confirmó que no integra AD09 hasta que cierren las migraciones de sus consumidores, así que no es urgente.

## Goal

_Describe the concrete result this task must produce._

specIR funciona igual con un sldb que escribe solo la dirección canónica, y ningún documento suyo se escribe con la forma vieja.

## Scope

_State what is in scope and what is out of scope._

src/specir, los datos que instala (src/specir/data y el spec de ejemplo en specir/), skills/use-specir y los tests que comparan esas direcciones. Fuera: las otras tres escrituras viejas, que specIR no usa, y mudar los documentos ya escritos en otros repos. También la función element de packages/specir/readers en el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir), que es de specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

Medido el 2026-12-17 con grep de "[A-Z][A-Za-z]+Doc:": 22 líneas en src, 271 en tests, 6 en specir y 2 en skills. 1. Correr la suite de los tests citados en Validation con el sldb instalado, que es el worktree /home/jp/wt/sldb-main (versión 0.1.17, commit 7ebece743, ya con AD07 y AD08), sin cambiar nada, y guardar la salida en runs/repro/ad08-antes.log: dice qué se rompe ya hoy. 2. Usar las funciones públicas de sldb.api que sldb confirmó el 2026-12-17: format_address arma el texto, parse_address lo lee, normalize_address lo lee aceptando también las formas viejas, y resolve_address lo resuelve contra un store. Comportamiento comprobado el 2026-12-17: normalize_address("ApiOperationDoc:op-x") da Address(store=None, space="st", model="ApiOperationDoc", document="op-x"), y format_address de eso da "st/ApiOperationDoc/op-x"; normalize_address("blog:st/ApiOperation/op-x") da store="blog". Para leer el modelo y el nombre de una dirección, en cualquiera de sus formas, se usan .model y .document de normalize_address; para escribirla, format_address(Address(...)) o la que ofrezca sldb.api para armarla desde modelo y nombre. 3. Reemplazar cada f"{modelo}:{nombre}" y cada comparación por prefijo, como row["doc"].startswith("CodeAnchorDoc:") en src/specir/impact.py, por esa función. Los módulos son impact.py, install.py, extract/routes.py, extract/django_drf.py, extract/plan.py, extract/control_check.py, extract/openapi.py, extract/dependencies.py, ux/dictionary.py, ux/matrix.py y mcp_extension.py. Cuidado: en install.py, _declaration_for usa modulo:Clase, que es una referencia de Python y no una dirección; esa no se toca. 4. Actualizar los datos y los tests. Un argumento que escribe una persona (por ejemplo el filtro view de ux/dictionary.py) se sigue aceptando en la forma que acepte sldb. 5. En kimun-plugin-specir (la ruta es ../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), element de readers.clj solo le quita el prefijo a Modelo:nombre. sldb ya acepta source_id y target_id canónicos, con la forma [store:]st/Modelo/nombre y opcionalmente /campo, #seccion o @campo al final. element debe dar el mismo término, que es el nombre del documento, para las dos formas: quita el store: inicial y el st/Modelo/ y descarta el sufijo /campo, #seccion o @campo. Agregar a tests/test_plugin.py una relación escrita en la forma canónica que dé el mismo hecho que la escrita en la vieja, y correr python3 scripts/refresh_manifests.py. 6. No reescribir los source_id y target_id de los RelationDoc que ya están en un store: lo hará un comando de sldb. 7. Las otras tres escrituras viejas, que quedan fuera, son las que sldb nombra en su nota AD08: sldb://, docs/ y st.{}. specIR no las escribe. 8. La materialización de cierre es un MaterializationDoc de deskops con target_identity src/specir/impact.py; se crea al cerrar con deskops add materialization.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- una vez al final, la suite completa de specIR en esta máquina (JP, 2026-12-17: si robocop2 está lento, se trabaja acá): PYTHONHASHSEED=0 PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome python -m pytest -q -n 8 tests

## Done When

_Name the observable condition that makes the task complete._

Los tres comandos de Validation pasan. Buscar "[A-Z][A-Za-z]+Doc:[a-z{]" en src no encuentra direcciones armadas a mano, y buscar f"{...}:{...}" con un modelo y un nombre tampoco.

FILE:instruccion
Preflight solo-TaskDoc de la tarea task-specir-usa-la-direccion-canonica-de-sldb: reformula el encargo tal como lo leería un ejecutor sin ningún otro contexto, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

