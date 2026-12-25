FILE:desk/tasks/task-mc-m3f-migrate-sh-declara-los-nodos-y-relaciones-del-spec-y-kimun-da-el-mismo-veredicto.md
---
sldb:
  by: agent
  at: '2026-12-18T07:07:55Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3f-migrate-sh-declara-los-nodos-y-relaciones-del-spec-y-kimun-da-el-mismo-veredicto
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh
- repo-kimun-plugin-specir:4508643
depends_on:
- task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh
pills: []
files:
- scripts/migrate.sh
- docs/modelo/migrate.md
- tests/test_migrate.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M3f migrate.sh declara los nodos y relaciones del spec y kimun da el mismo veredicto

## Rationale

_Explain why this task exists or the business driver behind it._

M3 cierra cuando, sobre copias, todo átomo, nodo y relación queda convertido o listado como pendiente, ninguno se pierde en silencio, y kimun da sobre lo mudado el mismo veredicto que daba leyendo el store de sldb (Done When de task-mc-m3-conocimiento-como-nodos-con-su-migracion). Los átomos los cubren M3b, M3d y M3e. Los nodos y relaciones del spec hoy solo se leen del store con los readers de kimun-plugin-specir (specir/readers, readers.clj); todavía no hay formas declaradas que puedan reemplazar al store.

## Goal

_Describe the concrete result this task must produce._

migrate.sh --spec toma las proposiciones que los readers sacan del store de sldb y las declara como formas en kimun/specir/spec.clj, en un proyecto kimun que es una copia. Sobre esa copia, kimun doctor da los mismos hallazgos de shapes antes de declarar (leyendo el store) y después (con las formas declaradas y sin los readers).

## Scope

_State what is in scope and what is out of scope._

specIR: scripts/migrate.sh, docs/modelo/migrate.md y tests/test_migrate.py. Fuera: borrar el store o los readers (es M7), tocar el plugin y mudar los repos de verdad.

## Implementation Path

_Outline the expected implementation route or affected surface._

Empieza cuando cierre M3e (task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh), porque las dos tocan migrate.sh.
1. Robar la fuente, no reimplementarla: las proposiciones del spec ya las produce el reader. kimun declare read --format json da data.read-propositions; cada una tiene r, a y b (b es {"term": ...} o un literal). Esa es la entrada. migrate.sh no vuelve a parsear el store.
2. migrate.sh --spec --project <copia>: corre declare read en la copia (que tiene el store de sldb y kimun.lock.edn con specir/onto y specir/readers), toma las read-propositions y las declara con kimun declare add --to kimun/specir/spec.clj --context specir.spec. Usa el mismo truco de ns que ya tiene el script para los átomos, y las formas de un mismo sujeto juntas en un (do ...).
3. Una proposición que kimun rechaza al declararla no detiene el script: va a "no mudados" con el error. El informe da cuántas se leyeron, cuántas se declararon y cuáles quedaron pendientes.
4. Veredicto: antes de declarar, guardar los hallazgos de kimun doctor (categoría shapes: code, doc y detalle). Después, en una segunda copia que tiene el spec.clj declarado y el lock solo con specir/onto (sin readers, para que no se lea el store), volver a correr doctor. El informe compara las dos listas: iguales, o la diferencia exacta.
5. tests/test_migrate.py: un caso con el store del blog (el mismo fixture que usa test_spec_verdict_over_an_sldb_store en kimun-plugin-specir/tests/test_plugin.py; se copia desde ahí y ese repo no se toca). Comprueba que el número de proposiciones declaradas es igual al número de leídas menos las pendientes, y que los hallazgos de shapes son los mismos en las dos copias.
6. Ensayo sobre una copia del repo specIR (git worktree o cp -r a /tmp/m3f-ensayo) con su store .sldb real. Log en runs/repro/m3f-ensayo.log e informe en runs/repro/m3f-informe.md.
Aclaraciones:
- Forma de cada proposición: (r a b). a y b van como símbolo si son {"term": X} (X tal cual, que ya viene calificado, p. ej. specir.onto/handled-by) y como cadena EDN si son literales, con la misma función edn() que ya usa el script.
- El truco de ns es el de migrate.sh y docs/modelo/migrate.md, sección Cómo escribe. Con la opción --spec, el archivo es kimun/specir/spec.clj, el contexto specir.spec y el require agrega los prefijos que aparezcan en las proposiciones.
- El sujeto es a. La unidad del (do ...) es el sujeto. Si un (do ...) se rechaza, se reintenta forma por forma, y solo las rechazadas van a pendientes, cada una con el mensaje de error del JSON de kimun (ok false).
- declare read --format json trae data.files (con propositions por archivo declarado) y data.read-propositions (lo que leen los readers). Para el spec se usa data.read-propositions.
- Hallazgos: kimun doctor --format json, los de la categoría shapes, comparados como conjunto de (code, doc, detalle). Iguales cierra la tarea. Si hay diferencia, la tarea no se cierra como hecha: se reporta al coordinador con la lista.
- Segunda copia: cp -r de la primera después de declarar; en ella se reescribe kimun.lock.edn solo con specir/onto. El script lo hace solo.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_migrate.py

## Done When

_Name the observable condition that makes the task complete._

Pasa tests/test_migrate.py. El informe del ensayo sobre la copia de specIR da las proposiciones leídas, declaradas y pendientes (cada pendiente con su error), y los hallazgos de shapes son iguales en las dos copias. Si difieren, la tarea no cierra: la diferencia se reporta al coordinador una por una.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m3f-migrate-sh-declara-los-nodos-y-relaciones-del-spec-y-kimun-da-el-mismo-veredicto. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
