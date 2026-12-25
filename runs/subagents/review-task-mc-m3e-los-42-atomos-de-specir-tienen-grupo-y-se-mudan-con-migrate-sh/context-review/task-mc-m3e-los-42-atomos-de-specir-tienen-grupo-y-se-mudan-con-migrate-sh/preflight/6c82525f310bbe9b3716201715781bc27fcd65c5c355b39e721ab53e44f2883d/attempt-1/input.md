FILE:desk/tasks/task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh.md
---
sldb:
  by: agent
  at: '2026-12-18T06:38:09Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- task-mc-m3d-las-clases-de-conocimiento-y-migrate-sh-usan-los-terminos-del-w3c
- desk/drawer/plans/modelo-coherente/m3-grupos.yaml
- desk/drawer/plans/modelo-coherente/decisiones.md
depends_on: []
pills: []
files:
- desk/drawer/plans/modelo-coherente/m3-grupos-specir.yaml
- scripts/migrate.sh
- docs/modelo/migrate.md
- tests/test_migrate.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M3e los 42 atomos de specIR tienen grupo y se mudan con migrate.sh

## Rationale

_Explain why this task exists or the business driver behind it._

M3 muda a kimun los átomos de specIR y de deskops (Done When de task-mc-m3-conocimiento-como-nodos-con-su-migracion). M3b y M3d cubren los 162 de deskops, con su lista m3-grupos.yaml. Los 42 átomos propios de specIR (desk/atoms) no tienen lista todavía.

## Goal

_Describe the concrete result this task must produce._

desk/drawer/plans/modelo-coherente/m3-grupos-specir.yaml asigna un grupo a cada uno de los 42 átomos de specIR, con el mismo formato y los mismos grupos que m3-grupos.yaml. migrate.sh acepta una lista y un checkout de origen cualesquiera. Hay un ensayo sobre una copia que muda los de specIR junto con los de deskops.

## Scope

_State what is in scope and what is out of scope._

specIR: desk/drawer/plans/modelo-coherente/m3-grupos-specir.yaml, scripts/migrate.sh, docs/modelo/migrate.md y tests/test_migrate.py. Fuera: mudar los repos de verdad (M3 se ensaya sobre copias), los nodos del spec y la ontología.

## Implementation Path

_Outline the expected implementation route or affected surface._


1. Clasificar los 42 archivos de desk/atoms de specIR en los grupos de m3-grupos.yaml: decisión, política, definición, restricción, estándar, capacidad, otro, no sé y de proceso. Las definiciones de cada grupo están en el inventario de deskops: /home/jp/proyectos/SLDB_1/deskops/desk/drawer/plans/conocimiento-a-specir/inventario.md, sección 2 ("Los átomos por lo que son") y sección 3 ("Átomos que en realidad son de proceso"). Se aplica la regla de JP del 2026-12-18 (decisiones.md): cuenta lo que el átomo es en términos del W3C. Una regla que se comprueba es una restricción; un término con su definición es una definición. Un átomo que cuenta cómo trabajar (un paso, un ritual o una costumbre de agente) es de proceso: queda como pill y no se muda.
2. Escribir m3-grupos-specir.yaml con las mismas claves que m3-grupos.yaml (fuente, nota, atomos, de_proceso, retirados_desde_el_inventario). Si un átomo admite dos grupos, lleva segundo_grupo y duda, como en m3-grupos.yaml. La fuente es "specir:desk/atoms".
3. Hoy migrate.sh lee los átomos de --deskops. Agregar --origen <nombre> (por defecto deskops) para que el prefijo del nodo de origen sea <nombre>.atoms/<id> y el identificador sea <nombre>:desk/atoms/<ruta>@<sha>. --deskops sigue funcionando y queda como alias de --checkout.
4. Un id que ya exista en el proyecto destino (el mismo término mudado desde los dos repos) no se pisa: va a "no mudados" con el motivo "ya existe un término con ese id".
5. tests/test_migrate.py: un caso con --origen specir sobre un checkout falso que compruebe el prefijo del origen y el choque de ids.
6. Ensayo: sobre un proyecto kimun nuevo en /tmp/m3e-ensayo, correr primero deskops (con m3-grupos.yaml) y después specIR (con m3-grupos-specir.yaml y --origen specir). Logs en runs/repro/m3e-ensayo.log y el informe en runs/repro/m3e-informe.md. El conteo final cuadra: 147 de deskops más los de specIR que se mudan, menos los choques listados.
Aclaraciones:
- 1 y 2: los archivos citados están en el repo; se leen ahí.
- 3: un átomo admite dos grupos cuando su respuesta cumple los criterios de ambos. Se elige el que mejor lo describe como grupo y el otro va en segundo_grupo, con una frase en duda.
- 4: no sé es para un átomo cuya respuesta no alcanza para clasificarlo. Como otro, no se muda: va a no mudados con su motivo.
- 5: se agrega la opción nueva --checkout <ruta>; --deskops queda como sinónimo de --checkout.
- 6: la copia es el proyecto kimun nuevo en /tmp/m3e-ensayo; los checkouts de origen solo se leen. runs/repro está en specIR.
- 7: 147 es lo que dio M3d (runs/repro/m3d-informe.md). Los de_proceso de specIR tampoco se mudan.
- 8: el choque se mide por el id del término sin prefijo (el sujeto de rdf/type), que es lo que comparten los dos orígenes. El prefijo es solo del nodo de origen.
- 9: el binario es /home/jp/proyectos/kimun/bin/kimun, que es el bin/kimun del repo kimun.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_migrate.py

## Done When

_Name the observable condition that makes the task complete._

m3-grupos-specir.yaml tiene una fila (o un id en de_proceso) por cada uno de los 42 archivos de desk/atoms, y ninguno queda fuera. Pasa tests/test_migrate.py. runs/repro/m3e-ensayo.log muestra kimun declare read sin errores y el informe da los conteos por clase de los dos orígenes. git status de los dos checkouts de origen no cambia en desk/atoms.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
