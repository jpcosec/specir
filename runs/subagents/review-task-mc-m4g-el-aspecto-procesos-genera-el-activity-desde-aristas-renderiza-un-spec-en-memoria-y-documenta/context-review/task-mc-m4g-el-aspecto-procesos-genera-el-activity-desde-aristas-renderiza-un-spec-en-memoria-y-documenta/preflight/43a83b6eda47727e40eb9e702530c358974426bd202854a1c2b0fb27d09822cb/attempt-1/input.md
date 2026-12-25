FILE:desk/tasks/task-mc-m4g-el-aspecto-procesos-genera-el-activity-desde-aristas-renderiza-un-spec-en-memoria-y-documenta.md
---
sldb:
  by: agent
  at: '2026-12-18T11:36:46Z'
  authority: generated
  via: create_document
id: task-mc-m4g-el-aspecto-procesos-genera-el-activity-desde-aristas-renderiza-un-spec-en-memoria-y-documenta
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- /home/jp/proyectos/SLDB_1/deskops/deskops/operations/flujo.py
- src/specir/visual/renderers/bpmn/graph.py
depends_on: []
pills: []
files:
- src/specir/visual/activity_from_edges.py
- src/specir/visual/render_file.py
- src/specir/visual/__init__.py
- tests/visual/test_activity_from_edges.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4g el aspecto procesos genera el activity desde aristas, renderiza un spec en memoria y documenta los ids BPMN

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos). Su Scope dice que el aspecto procesos incluye los tres pedidos de deskops del 2026-12-16: (1) generar un spec activity desde aristas del grafo, con una rama por arista, la etiqueta "relation_type [condición]" y las aristas terminales como pasos finales; (2) que render_to_file acepte el spec como dict, sin YAML temporal; (3) un id de elemento BPMN estable y documentado por paso. Hoy deskops hace (1) a mano en deskops/operations/flujo.py (_spec y _label) y (2) con un tempfile, y lo borra cuando specIR lo ofrezca. (3) casi existe: graph.py arma Task_<paso>, Gateway_<paso>, Event_<paso>, StartEvent_ y EndEvent_ con _ncname(step.id), y uid() solo agrega _2 en un choque. Falta documentarlo y probarlo. Esto es código de specIR, no la ontología del plugin, así que no choca con M4f.

## Goal

_Describe the concrete result this task must produce._

specIR ofrece activity_from_edges, que roba y generaliza el _spec de deskops; render_to_file acepta un dict además de una ruta; y el id BPMN por paso queda documentado y probado.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/visual/activity_from_edges.py (nuevo), src/specir/visual/__init__.py (exportarlo), src/specir/visual/render_file.py, docs/ (una sección sobre ids BPMN en el doc de BPMN que ya exista; si no hay, en docs/modelo/procesos.md) y tests/visual/test_activity_from_edges.py (nuevo). Fuera: tocar deskops (se le avisa por su inbox al cerrar para que borre su copia), la ontología del plugin y los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. src/specir/visual/activity_from_edges.py, con activity_from_edges(edges, *, spec_id, title, step_label=None, terminal_step=None, partition=None, end="fin") -> dict.
   - edges: lista de dicts con source_id, target_id, relation_type, condition (opcional) y attributes (opcional, con terminal: bool).
   - Un paso por nodo (nombre = lo que va después del último "/" del id, como name_of de deskops). Su label es step_label(nombre) si se da; si no, el nombre.
   - Una rama por arista no terminal: clave "relation_type [condición]" (la condición solo si existe y mide 40 caracteres o menos; con attributes.manual se agrega " (manual)"), valor el paso destino.
   - Una arista terminal (attributes.terminal true) va al paso final que devuelve terminal_step(arista) -> (id, label). Por defecto es ("fin-" + relation_type, relation_type). Cada paso final tiene next: end.
   - Con partition, cada paso lleva esa partition.
   - start: el primer paso que no es destino de ninguna arista; si todos lo son, el primero en orden.
   - Devuelve {"id": spec_id, "title": title, "type": "activity", "version": "0.1", "data": {"start", "end", "steps"}}.
   - Docstring de módulo: de dónde se robó (deskops/operations/flujo.py, _spec y _label, 2026-12-16).
2. render_file.py: render_to_file(spec, out=".", renderer=None), donde spec es str | Path | Mapping. Con un Mapping, el nombre de salida es spec["id"]. Usar el cargador que ya existe para dicts si hay uno (buscar en load_spec y en schema.py). Si solo existe el de archivo, escribir el YAML en un directorio temporal dentro de la función (es el mismo comportamiento, pero en specIR y no en cada consumidor) y decirlo en el reporte. Las rutas siguen funcionando igual.
3. Documentar los ids BPMN: Task_<paso>, Gateway_<paso>, Event_<paso>, StartEvent_<start> y EndEvent_<end>, con <paso> pasado por _ncname (los caracteres fuera de [A-Za-z0-9_.-] se vuelven _, y un _ inicial si el primero no es letra ni _). Solo un choque agrega _2, _3.
4. tests/visual/test_activity_from_edges.py:
   - Tres aristas tipo deskops (dos normales, una con condición, una terminal): el spec tiene un paso por nodo, una rama por arista con la etiqueta exacta, y el paso final con next fin.
   - render_to_file(dict, tmp, renderer="bpmn") produce un .bpmn llamado <id>.bpmn, y contiene Task_<paso> para cada paso.
   - Ids estables: renderizar dos veces el mismo dict da los mismos ids, y un paso "a b" da Task_a_b.
   - render_to_file con una ruta sigue pasando (tests/visual/test_bpmn.py sin cambios).

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/visual/test_activity_from_edges.py tests/visual/test_bpmn.py tests/visual/test_render_from_view.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación; activity_from_edges y render_to_file con dict están exportados en specir.visual; el doc dice cómo se forma el id BPMN de cada paso.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m4g-el-aspecto-procesos-genera-el-activity-desde-aristas-renderiza-un-spec-en-memoria-y-documenta. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
