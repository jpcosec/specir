---
sldb:
  by: agent
  at: '2026-12-12T18:48:06Z'
  authority: generated
  via: save_document_payload
# board-xxx
id: board-001
# Affected workspace or domain
scope: desk
# List of task-xxx paths
tasks:
- desk/tasks/task-los-exportes-de-texto-leen-la-vista-que-resuelve-sldb-y-se-borra-la-representacion-paralela-de-speci.md
- desk/tasks/task-una-entidad-del-dominio-tiene-atributos-y-relaciones-con-otras-entidades-el-extract-las-llena-desde.md
- desk/tasks/task-specir-install-siembra-la-composicion-de-la-pantalla-del-catalogo-como-documento-del-store.md
- desk/tasks/task-se-borran-la-pagina-del-catalogo-de-specir-y-catalogannotationsdoc-que-reemplaza-la-composicion-en-s.md
- desk/tasks/task-el-extract-de-pantallas-usa-los-facts-de-rutas-y-enlaces-de-sldb-cada-pantalla-trae-su-ruta-y-link-n.md
- desk/tasks/task-se-retira-bpmn-viewer-el-renderer-bpmn-escribe-solo-el-bpmn-el-html-de-un-diagrama-es-reader-html.md
- desk/tasks/task-la-notacion-bpmn-de-specir-dibuja-el-evento-de-inicio-como-circulo-hueco-y-da-glifo-propio-a-eventos.md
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

- los exportes de texto leen la vista que resuelve sldb, y se borra la representación paralela de specir.visual [draft] - Que haya una sola representación de un diagrama, la vista resuelta de sldb, y que los exportes de texto partan de ella.
- una entidad del dominio tiene atributos y relaciones con otras entidades, el extract las llena desde los modelos de Django y la notación ORCA las muestra [draft] - Que specIR describa los objetos de un sistema con sus atributos, sus relaciones y lo que se puede hacer con ellos.
- specir install siembra la composición de la pantalla del catálogo como documento del store [draft] - Que la pantalla del catálogo de specIR exista como dato que surface arma, sin interfaz en specIR.
- se borran la página del catálogo de specIR y CatalogAnnotationsDoc, que reemplaza la composición en surface [draft] - Que el catálogo se vea y se exporte solo desde surface.
- el extract de pantallas usa los facts de rutas y enlaces de sldb: cada pantalla trae su ruta y Link/NavLink navegan [draft] - Que la pantalla de un componente lleve la ruta que la sirve y que un Link/NavLink con to literal dé navigates_to hacia la pantalla de esa ruta, sin pantallas duplicadas por ruta.
- se retira bpmn_viewer: el renderer bpmn escribe solo el .bpmn, el HTML de un diagrama es reader-html [draft] - Que specIR no tenga visor BPMN propio: --renderer bpmn escribe el .bpmn y nada más.
- la notación BPMN de specIR dibuja el evento de inicio como círculo hueco y da glifo propio a eventos intermedios y tareas tipadas [draft] - Que la notación BPMN de specIR se acerque a BPMN 2.0: inicio como círculo hueco y un glifo por tipo de evento intermedio y de tarea, solo con datos en bpmn.yml.
