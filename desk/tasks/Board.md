---
sldb:
  by: agent
  at: '2026-12-13T00:23:57Z'
  authority: generated
  via: save_document_payload
# board-xxx
id: board-001
# Affected workspace or domain
scope: desk
# List of task-xxx paths
tasks:
- desk/tasks/task-los-exportes-de-texto-leen-la-vista-que-resuelve-sldb-y-se-borra-la-representacion-paralela-de-speci.md
- desk/tasks/task-specir-install-siembra-la-composicion-de-la-pantalla-del-catalogo-como-documento-del-store.md
- desk/tasks/task-se-borran-la-pagina-del-catalogo-de-specir-y-catalogannotationsdoc-que-reemplaza-la-composicion-en-s.md
- desk/tasks/task-specir-se-declara-como-paquete-de-sldb-packagedeclaration-entry-point-sldb-plugins-y-specir-install.md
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
- specir install siembra la composición de la pantalla del catálogo como documento del store [draft] - Que la pantalla del catálogo de specIR exista como dato que surface arma, sin interfaz en specIR.
- se borran la página del catálogo de specIR y CatalogAnnotationsDoc, que reemplaza la composición en surface [draft] - Que el catálogo se vea y se exporte solo desde surface.
- specIR se declara como paquete de sldb: PackageDeclaration, entry point sldb.plugins y specir install sobre install_package [draft] - Que specIR exponga un PLUGIN con declaration (sus modelos, tipos de relación, reglas y vistas como semillas, y sus 12 notaciones) y mcp_extension, registrado en el entry point sldb.plugins, de modo que sldb stores install-package specir instale lo mismo que specir install y sldb mcp cargue la extensión sin --extension.
