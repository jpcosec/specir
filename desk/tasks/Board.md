---
sldb:
  by: agent
  at: '2026-12-12T21:45:02Z'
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
- desk/tasks/task-los-exportes-d2-y-plantuml-respetan-la-contencion-de-boundary-los-colores-neutrales-de-style-kinds-y.md
- desk/tasks/task-los-exportes-de-un-diagrama-state-no-fallan-en-json-y-dibujan-compuestos-acciones-e-inicial-interna.md
- desk/tasks/task-el-render-de-mermaid-pasa-a-mmdc-una-configuracion-de-puppeteer-sin-gpu.md
- desk/tasks/task-specir-exporta-un-statechart-a-scxml-y-a-python-statemachine.md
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
- los exportes d2 y plantuml respetan la contención de boundary, los colores neutrales de style.kinds y los ids con guion [draft] - Que d2 y plantuml dibujen un componente con boundaries y style.kinds igual que mermaid: cada miembro una vez dentro de su contenedor, con los colores neutrales, y con ids con guion.
- los exportes de un diagrama state no fallan en json y dibujan compuestos, acciones e inicial interna [draft] - Que un spec state con compuestos, acciones e inicial interna salga completo en json, plantuml y mermaid, y que la ayuda avise de las comillas en on.
- el render de mermaid pasa a mmdc una configuración de puppeteer sin GPU [draft] - Que toda llamada de specIR a mmdc use una configuración de puppeteer sin GPU, sin depender de que el agente exporte variables.
- specIR exporta un statechart a SCXML y a python-statemachine [draft] - Que un spec state se exporte a SCXML válido y a python-statemachine, ejecutable.
