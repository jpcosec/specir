FILE:desk/tasks/task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element.md
---
sldb:
  by: agent
  at: '2026-12-18T12:25:29Z'
  authority: generated
  via: create_document
id: task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m6-aviso-de-deskops-a-specir
- desk/drawer/plans/modelo-coherente/decisiones.md
- scripts/migrate.sh
- tests/test_migrate.py
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- src/specir/closeout_notice.py
- src/specir/cli.py
- docs/modelo/aviso-de-cierre.md
- tests/test_closeout_notice.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M6a specIR comprueba el aviso de cierre de deskops y declara en kimun la verificación del elemento

## Rationale

_Explain why this task exists or the business driver behind it._

M6 (task-mc-m6-aviso-de-deskops-a-specir): cerrar una tarea actualiza el estado del elemento del spec que implementa (JP, 2026-12-17). El contrato está acordado con deskops (decisiones.md del plan, sección "2026-12-18: el contrato del aviso de cierre"), y deskops implementa su lado: manda una nota con task, commit, tests, materializations e implements. Del lado de specIR falta quien la reciba. Hoy verified-at "se escribe a mano" (onto.clj del plugin, relación verified-at). Ninguna pieza existente recibe una nota de cierre: specir impact va en la dirección contraria (de un cambio de archivo a las tareas). La escritura en kimun roba la forma de scripts/migrate.sh (kimun declare add, con KIMUN_BIN).

## Goal

_Describe the concrete result this task must produce._

specir closeout-notice <nota> --project <proyecto kimun> lee la nota de cierre y comprueba commit y tests. Por cada elemento de implements declara en kimun verified-at, la evidencia y el cierre con PROV, e imprime el resultado. Lo que no pudo hacer sale con su motivo. Con ese texto se hace a mano deskops message ack.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/closeout_notice.py (nuevo), el comando en src/specir/cli.py, docs/modelo/aviso-de-cierre.md (nuevo) y tests/test_closeout_notice.py (nuevo). Fuera: deskops (implementa su lado), hacer el ack (lo hace quien corre el comando, con el CLI de deskops) y la prueba de punta a punta con el deskops real (M6b, cuando deskops lo integre).

## Implementation Path

_Outline the expected implementation route or affected surface._

1. src/specir/closeout_notice.py, con read_notice(path) -> dict.
   - Lee el frontmatter de la nota de inbox y su cuerpo YAML.
   - Exige exactamente las cinco claves del contrato: task, commit, tests, materializations e implements. Si falta alguna o sobra otra, ValueError con el nombre.
2. check_and_declare(notice, *, project, repos) -> Report.
   - repos mapea un nombre a su checkout. Lo da el llamador; por defecto se resuelve con desk/registry/repo-*.md de deskops, como hace closeout, o con un --repo nombre=ruta repetible.
   - commit puede ser un sha local del repo de la tarea o repo-<name>:<sha>. Se comprueba con git cat-file -e <sha>^{commit} en el checkout.
   - Cada test, local o repo-<name>:<ruta>, se comprueba con git cat-file -e <sha>:<ruta>.
   - Cada elemento de implements tiene que existir en el proyecto kimun como sujeto de alguna proposición del contexto specir.spec. Se comprueba con kimun declare read --format json, como hace migrate.sh --spec.
   - Por cada elemento que existe, con commit y tests ok, declara con kimun declare add --to kimun/specir/spec.clj --context specir.spec:
     - (specir.onto/verified-at <el> "<sha>");
     - por cada test, (rdf/type <ev> prov/Entity), (dcterms/identifier <ev> "<repo>:<ruta>@<sha>"), (specir.onto/evidenced-by <el> <ev>) y (prov/wasGeneratedBy <ev> <cierre>);
     - (rdf/type <cierre> prov/Activity) y (dcterms/identifier <cierre> "<task>").
     - Los ids son <ev> = evidence-<hash corto de la ruta y el sha> y <cierre> = closeout-<task>.
     - Se usa (do ...) para agrupar, como permite declare add.
   - Report: declarados (elemento, sha), rechazados (elemento o test, motivo).
3. cli.py: specir closeout-notice <nota> --project <dir> [--repo nombre=ruta ...]. Imprime el Report en texto: una línea por elemento declarado y una por rechazo con su motivo. Sale con 0 si declaró al menos uno y no hubo rechazos, 1 si hubo rechazos y 2 si la nota está mal formada.
4. docs/modelo/aviso-de-cierre.md: el contrato (citando decisiones.md), el comando y cómo se hace el ack con su salida.
5. tests/test_closeout_notice.py, sin mocks, con kimun real (KIMUN_BIN o el de <SPECIR_WORKSPACE>/../kimun/bin/kimun, como _kimun_bin en tests/test_migrate.py), y skip si no está.
   - Un proyecto kimun temporal bajo git, con kimun/specir/spec.clj que declara capability-x (rdf/type specir.onto/Capability) en specir.spec.
   - Un repo temporal con un commit que trae tests/test_x.py.
   - Nota buena: declara verified-at y la evidencia, y declare read las muestra.
   - Nota con un test que no está en el commit: rechazo con motivo, y sin declaración para ese elemento.
   - Nota con un elemento inexistente: rechazo "no existe en specir.spec".
   - Nota con una clave de más: sale con 2.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación. El comando declara en kimun verified-at y la evidencia de un elemento con commit y tests válidos, rechaza con motivo los casos malos, y docs/modelo/aviso-de-cierre.md lo explica.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m6a-specir-comprueba-el-aviso-de-cierre-de-deskops-y-declara-en-kimun-la-verificacion-del-element. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
