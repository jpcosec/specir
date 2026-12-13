---
sldb:
  by: agent
  at: '2026-12-13T06:28:06Z'
  authority: generated
  via: save_document_payload
# board-xxx
id: board-001
# Affected workspace or domain
scope: desk
# List of task-xxx paths
tasks:
- desk/tasks/task-specir-install-siembra-la-composicion-de-la-pantalla-del-catalogo-como-documento-del-store.md
- desk/tasks/task-se-borran-la-pagina-del-catalogo-de-specir-y-catalogannotationsdoc-que-reemplaza-la-composicion-en-s.md
- desk/tasks/task-la-notacion-activity-de-specir-declara-contains-como-nest-para-que-la-vista-traiga-la-contencion-gru.md
- desk/tasks/task-specir-lee-event-y-cond-de-las-transiciones-de-state-en-vez-de-on-y-guard.md
- desk/tasks/task-specir-exporta-un-statechart-a-scxml-y-a-python-statemachine-desde-la-vista-resuelta.md
- desk/tasks/task-el-extract-de-django-usa-el-target-resuelto-de-sldb-para-los-foreignkey-simbolicos-settings-auth-use.md
# List of pill-xxx paths
pills:
- desk/contexts/pills.md
# List of ritual-xxx paths
rituals:
- desk/rituals/phase.md
- desk/rituals/execution.md
- desk/rituals/testing.md
- desk/rituals/closeout.md
# DAG phases: id, tasks, integration
phases: []
# e.g., system:sldb
tags: []
---

# IR Board

## Purpose

_Explain what this board routes and why it exists._

Route the active execution set for IR.

## Notes

_Add short operational notes about the current routed set._

Estado al 2026-11-21 (09:40 UTC): IR13, gate de retiro de spec2viz. specir retirement check (con --path de deskops, UIs/graph_ui, pron, sldb y spec2viz/.sldb) da 0 dependencias en sldb, deskops, pron, graph_ui e IR. Quedan 19 en el store spec2viz/.sldb (G5) y la fila SV-A17, que depende de él. Cerradas hoy: filas de validate (3d0a436, closeout 9c343b9) y oráculos de paridad congelados en goldens (c47111d, closeout 3bbc758); el script de grabación quedó en /mnt/ssd/proyectos/SLDB_1/reports/spec2viz-goldens/. Espera a JP la task.decision 'JP decide: declarar el retiro de spec2viz, sacar spec2viz/.sldb del universo del comprobador y archivar el repo' (acta, puntos 2 y 8, más la declaración).

## Task Details

_Generated from the task references above._

- specir install siembra la composición de la pantalla del catálogo como documento del store [draft] - Que la pantalla del catálogo de specIR exista como dato que surface arma, sin interfaz en specIR.
- se borran la página del catálogo de specIR y CatalogAnnotationsDoc, que reemplaza la composición en surface [draft] - Que el catálogo se vea y se exporte solo desde surface.
- la notación activity de specIR declara contains como nest para que la vista traiga la contención grupo-paso [draft] - Que activity.yml declare el link contains con draw: nest (como component.yml) y los exportes de actividad lean la contención de la vista en vez de data.group.
- specIR lee event y cond de las transiciones de state en vez de on y guard [draft] - Que los exportadores y lo que lea transiciones de state en specIR use event/cond (y type internal/external donde aplique), sin depender de on/guard.
- specIR exporta un statechart a SCXML y a python-statemachine desde la vista resuelta [draft] - Que un spec state se exporte a SCXML 1.0 válido y a la definición de python-statemachine 3.x, ejecutable.
- el extract de Django usa el target resuelto de sldb para los ForeignKey simbólicos (settings.AUTH_USER_MODEL, import, self) [draft] - Que el extract arme la arista relates_to hacia la entidad que sldb resuelve, y que lo unresolved quede como advertencia con su via.
