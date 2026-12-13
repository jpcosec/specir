---
sldb:
  by: agent
  at: '2026-12-13T15:31:12Z'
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
- desk/tasks/task-test-reading-through-every-tool-leaves-every-store-untouched-falla-solo-en-la-suite-completa-de-spec.md
- desk/tasks/task-las-funciones-de-specir-con-complejidad-ciclomatica-mayor-a-25-se-parten-sin-cambiar-su-salida.md
- desk/tasks/task-las-funciones-de-specir-con-mas-de-5-parametros-reciben-un-objeto-de-parametros-sin-cambiar-su-salid.md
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
- test_reading_through_every_tool_leaves_every_store_untouched falla solo en la suite completa de specIR [draft] - Que la prueba pase de forma estable en la suite completa, o que el digest excluya con criterio lo que sldb escribe legítimamente al leer (y decirlo).
- las funciones de specIR con complejidad ciclomática mayor a 25 se parten sin cambiar su salida [draft] - Que lizard -l python -C 25 -w src no marque ninguna función, con la salida de cada exporte y de impact idéntica.
- las funciones de specir con más de 5 parámetros reciben un objeto de parámetros sin cambiar su salida [draft] - Que ruff check --select PLR0913 src no marque nada, sin cambiar salidas ni la API pública (CLI, sldb.plugins, mcp_extension).
