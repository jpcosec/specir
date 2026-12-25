FILE:desk/tasks/task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia.md
---
sldb:
  by: agent
  at: '2026-12-18T05:26:09Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun
- desk/drawer/plans/modelo-coherente/m3-grupos.yaml
depends_on:
- task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun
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

# mc M3b migrate.sh muda los atomos de deskops a kimun, ensayado sobre una copia

## Rationale

_Explain why this task exists or the business driver behind it._

M3 muda a kimun los 162 átomos de conocimiento de deskops. La lista revisada (átomo → grupo) está en desk/drawer/plans/modelo-coherente/m3-grupos.yaml. Las clases destino las agrega M3a. Antes de tocar nada real, el script se ensaya sobre una copia.

## Goal

_Describe the concrete result this task must produce._

scripts/migrate.sh de specIR lee m3-grupos.yaml y los átomos de deskops, y declara cada átomo de conocimiento en un proyecto kimun con kimun declare add. Hay un ensayo en una copia con su informe. El repo de origen no cambia.

## Scope

_State what is in scope and what is out of scope._

specIR: scripts/migrate.sh, docs/modelo/migrate.md (qué hace, qué no muda y por qué) y tests/test_migrate.py. Fuera: correr la migración sobre specIR real (es M3c, después del OK de JP a la tabla), borrar átomos de deskops y tocar kimun-plugin-specir.

## Implementation Path

_Outline the expected implementation route or affected surface._



Empieza cuando M3a (task-mc-m3a-cada-grupo-de-conocimiento-tiene-su-clase-en-kimun) esté cerrada: necesita sus clases.
Uso: scripts/migrate.sh --deskops <checkout de deskops> --project <proyecto kimun destino> [--lista desk/drawer/plans/modelo-coherente/m3-grupos.yaml].
1. Tabla de grupos (supuesta mientras JP no la confirme), en una sola tabla al principio del script:
   - decisión → specir.onto/Decision
   - política → specir.onto/Guideline
   - definición → specir.onto/Term
   - restricción y estándar → specir.onto/Constraint
   - capacidad → specir.onto/Capability
   - otro y no sé: no se mudan
   Los átomos de "de_proceso" no se mudan, porque quedan como pills en deskops.
2. Por cada átomo que se muda, se lee desk/atoms/**/<id>.md del checkout de deskops (frontmatter más la sección "## Answer"; en un ADR, sus campos) y se escriben, con kimun declare add --to kimun/specir/conocimiento.clj --context specir.conocimiento:
   - (rdf/type <id> <clase>)
   - (dcterms/title <id> "<title>")
   - El texto: en un Term va (skos/definition <id> "<answer>"); en los demás, (dcterms/description <id> "<answer>"). En un AtomAdrDoc, su contexto y sus consecuencias van en decision-context y decision-consequences.
   - (prov/wasDerivedFrom <id> "deskops:desk/atoms/<ruta>@<sha del checkout>")
   - (specir.onto/spec-status <id> specir.onto/por-implementar). Nada entra como implementado: eso lo dan después las anclas y las personas (M1).
   El id del término es el id del átomo sin el prefijo "atom-".
3. Un átomo que no se encuentra o no se puede leer no detiene el script: va a la lista de "no mudados" del informe, con su motivo.
4. Al final, el script escribe un informe en el proyecto destino (kimun/specir/migrate-informe.md) con: cuántos mudó por clase, los no mudados con su motivo, los de proceso, y los 27 dudosos con su segundo grupo para que una persona los revise. El script no escribe nada en el checkout de deskops.
5. tests/test_migrate.py prueba el script sobre una copia mínima: tres átomos de ejemplo (una decisión, una definición y uno de proceso) en un deskops falso armado en tmp_path, y un proyecto kimun armado como en tests/test_plugin.py de kimun-plugin-specir (_lock con onto). Comprueba que kimun declare read da los dos tipos esperados, que el de proceso no aparece y que el informe los cuenta.
6. Ensayo real: correr el script con --deskops /home/jp/proyectos/SLDB_1/deskops sobre un proyecto kimun nuevo en /tmp. Guardar la salida en runs/repro/m3b-ensayo.log y copiar el informe a runs/repro/m3b-informe.md. Comprobar con kimun declare read que el proyecto evalúa y cuenta 147 menos los no mudados.
Aclaraciones:
- m3-grupos.yaml tiene tres claves: atomos (cada fila con atom, grupo y, si es dudoso, segundo_grupo y duda), de_proceso (una lista de ids) y retirados_desde_el_inventario. Un átomo es dudoso si su fila tiene duda o segundo_grupo. Se muda por su grupo, que es el primero, y además va a la sección de dudosos del informe.
- Un ADR es el archivo cuyo frontmatter trae los campos de AtomAdrDoc (context y consequences). Se muda como Decision.
- Las rutas de --to son relativas a --project. El binario es $KIMUN_BIN, o kimun del PATH si no está definido.
- Del test de kimun-plugin-specir solo se copia la forma de armar kimun.lock.edn (una línea {:id specir/onto :path "<ruta del paquete onto>"}); ese repo no se toca.
- Cuentas esperadas para la tabla supuesta: se mudan los grupos decisión 13, política 53, definición 21, restricción 10, estándar 11 y capacidad 39, es decir 147 átomos. No se mudan otro (12) ni no sé (3). El ensayo debe dar 147 menos los no mudados, y el informe nombra cada uno.
- El sha es git rev-parse HEAD del checkout de deskops. Si tiene cambios sin commitear en desk/atoms, el informe lo dice y usa igual ese sha.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_migrate.py

## Done When

_Name the observable condition that makes the task complete._

Pasa tests/test_migrate.py. runs/repro/m3b-ensayo.log muestra el ensayo contra el deskops real, con kimun declare read sin errores, y runs/repro/m3b-informe.md da los conteos por clase y los no mudados con su motivo. git -C /home/jp/proyectos/SLDB_1/deskops status queda igual que antes del ensayo.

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

FILE:instruccion
Cold-bundle de la tarea task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
