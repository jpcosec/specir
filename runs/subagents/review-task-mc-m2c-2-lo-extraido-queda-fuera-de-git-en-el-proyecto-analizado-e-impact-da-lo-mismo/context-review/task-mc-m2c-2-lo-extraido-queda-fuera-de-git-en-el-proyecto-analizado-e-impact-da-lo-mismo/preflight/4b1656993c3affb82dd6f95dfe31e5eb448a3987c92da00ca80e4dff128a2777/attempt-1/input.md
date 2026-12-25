FILE:desk/tasks/task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo.md
---
sldb:
  by: agent
  at: '2026-12-18T13:20:59Z'
  authority: generated
  via: create_document
id: task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora
- desk/drawer/plans/modelo-coherente/m2c-borrador.md
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- src/specir/extract/write.py
- src/specir/impact.py
- tests/extract/test_extracted_is_ignored.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2c-2 lo extraído queda fuera de git en el proyecto analizado e impact da lo mismo

## Rationale

_Explain why this task exists or the business driver behind it._

M2 (task-mc-m2-extraccion-liviana) pide que nada de lo extraído se versione y que impact dé lo mismo que antes (README del plan, fila M2). M2c-1 lleva lo extraído a kimun como declaraciones ignoradas por git. Pero specir impact lee el grafo, las anclas y los documentos de trabajo de los otros desks con la API de sldb (src/specir/impact.py), y esos desks siguen en sldb hasta M7. sldb lee los documentos desde el disco y no desde la lista de git, así que specir/extracted/ y specir/anchors/ pueden quedar ignorados sin que impact cambie. Además, M2b dejó un respaldo por description en impact.py (_anchor_names_of y nodes_for_files) y en write.py (_flag_moved_legacy), para lo ya guardado "hasta M2c". Como cada pasada regenera lo extraído, ese respaldo ya no hace falta.

## Goal

_Describe the concrete result this task must produce._

La escritura de la extracción agrega specir/extracted/ y specir/anchors/ al .gitignore del proyecto analizado. impact da el mismo resultado con esos documentos ignorados, y el respaldo por description de M2b desaparece.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/extract/write.py, src/specir/impact.py, sus pruebas (tests/extract y tests/test_impact_reaches_work_documents.py) y una prueba nueva, tests/extract/test_extracted_is_ignored.py. Fuera: mover impact a kimun (los otros desks siguen en sldb hasta M7) y cambiar los extractores.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. write.py, al escribir un plan: si la raíz del proyecto (la carpeta que tiene el .sldb) está en un repo git, agrega specir/extracted/ y specir/anchors/ a su .gitignore si no están, y nada más. Si no está en git, no hace nada.
   - .sldb/store.yaml sigue versionado, aunque liste rutas ignoradas: se regeneran con una pasada (m2-lo-esencial.md, "Dónde vive lo extraído").
   - Si sldb necesita algo más para un store con documentos ausentes tras un clone, no se resuelve aquí: se reporta.
2. Quitar el respaldo por description:
   - impact.py: _anchor_names_of lee solo anchors, y nodes_for_files deja de buscar path:line en description.
   - write.py: _flag_moved_legacy lee solo anchors.
   - Se borran los comentarios "el respaldo se va con M2c".
   - Si una prueba dependía del respaldo, se corrige para que extraiga de nuevo, no para que guarde description.
3. tests/extract/test_extracted_is_ignored.py, sin mocks:
   - Copia a tmp_path un proyecto de fixture que ya usan las pruebas de extracción (el blog de tests/fixtures/blog_app o el de test_extract_python_cli). Le hace git init y commit, y extrae con la misma API que esas pruebas.
   - Afirma que git status --porcelain no muestra nada bajo specir/extracted/ ni specir/anchors/, y que .gitignore los tiene.
   - Afirma que specir impact sobre un archivo del proyecto (work_documents_for_files o affected, como tests/test_impact_reaches_work_documents.py) da lo mismo que en una copia idéntica donde se borra .gitignore antes de extraer. Se comparan las dos salidas enteras.
4. Correr la validación y además la suite completa de specIR, que no debe tener fallos nuevos frente a main (último main: 593 passed, 9 skipped, 1 xfailed antes de M4g y M6; la cuenta sube por las pruebas nuevas).

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract tests/test_impact_reaches_work_documents.py tests/test_extract_python_cli.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación. Tras extraer, git status del proyecto no muestra lo extraído, impact da lo mismo que con lo extraído versionado, ya no queda ningún respaldo por description, y la suite completa no tiene fallos nuevos.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
