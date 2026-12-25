FILE:desk/tasks/task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora.md
---
sldb:
  by: agent
  at: '2026-12-18T13:05:25Z'
  authority: generated
  via: create_document
id: task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m2-extraccion-liviana
- desk/drawer/plans/modelo-coherente/m2c-borrador.md
- desk/drawer/plans/modelo-coherente/m2-lo-esencial.md
- scripts/migrate.sh
- tests/test_migrate.py
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- src/specir/extract/to_kimun.py
- src/specir/cli.py
- docs/modelo/extraido-en-kimun.md
- tests/extract/test_to_kimun.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M2c-1 lo extraído queda como declaraciones de kimun en un archivo que git ignora

## Rationale

_Explain why this task exists or the business driver behind it._

M2 (task-mc-m2-extraccion-liviana) pide que lo extraído no se versione (m2-lo-esencial.md, "Dónde vive lo extraído"). Hoy los extractores escriben documentos de sldb en specir/extracted/ y specir/anchors/ del proyecto, y los readers de kimun-plugin-specir solo ven lo que git lista. El borrador m2c-borrador.md, sección "Respuesta (2026-12-18)", comprobó que kimun carga los .clj de declaraciones bajo kimun/ aunque git los ignore. Por eso lo extraído puede vivir como declaraciones en kimun/specir/extraido.clj, en .gitignore. La mecánica ya existe en scripts/migrate.sh (main_spec): leer con los readers sobre una copia bajo git y declarar las read-propositions. Aquí se roba como función de specIR, que la pasada de extracción usa.

## Goal

_Describe the concrete result this task must produce._

specir extract kimun --store <store de sldb extraído> --project <proyecto kimun> declara en <project>/kimun/specir/extraido.clj (contexto specir.extraido) lo que los readers leen del store, más la pasada como prov/Activity, y agrega esa ruta al .gitignore del proyecto. El veredicto de shapes del proyecto con esas declaraciones es el mismo que con los readers sobre el store.

## Scope

_State what is in scope and what is out of scope._

specIR: src/specir/extract/to_kimun.py (nuevo), el subcomando en src/specir/cli.py (grupo extract), docs/modelo/extraido-en-kimun.md (nuevo) y tests/extract/test_to_kimun.py (nuevo). Fuera: cambiar los extractores ni write.py; specir impact (es M2c-2); scripts/migrate.sh queda como está (es la herramienta de M7).

## Implementation Path

_Outline the expected implementation route or affected surface._

1. src/specir/extract/to_kimun.py, con declare_extracted(store, project, *, commit=None) -> Report.
   - Copia los documentos extraídos del store (specir/extracted, specir/anchors y .sldb/store.yaml) a un directorio temporal bajo git, con un kimun.lock.edn que incluye specir/onto y specir/readers (las rutas se toman del lock del proyecto si las tiene; si no, de KIMUN_PLUGIN_SPECIR o <SPECIR_WORKSPACE>/../../kimun-plugins/kimun-plugin-specir/packages/specir, como hace tests/test_migrate.py). Ahí corre kimun declare read --format json y toma data.read-propositions.
   - Convierte cada proposición en una forma, como main_spec de migrate.sh: (r a b), sin repetir y agrupada por sujeto. Las que no se pueden escribir como forma van al Report como pendientes.
   - Prepara kimun/specir/extraido.clj con (ns specir.extraido (:require ...)) con los prefijos que usan las formas. Si ya existe, lo vacía primero: la pasada lo regenera entero. Usa kimun edit o declare para crearlo; nunca se escribe el .clj a mano. Si kimun no ofrece vaciarlo, se borra el archivo y se crea de nuevo con kimun.
   - Declara las formas con kimun declare add --to kimun/specir/extraido.clj, en lotes (do ...) por sujeto como migrate.sh, o en un solo (do ...) si kimun lo acepta (es más rápido; se mide y se reporta).
   - Pasada: (rdf/type extraction-<sha12> prov/Activity) y (dcterms/identifier extraction-<sha12> "<repo>@<sha>"), con sha el commit del árbol extraído (commit= o git rev-parse HEAD del store) y repo el nombre de su carpeta. Por cada sujeto, (prov/wasGeneratedBy <sujeto> extraction-<sha12>).
   - Agrega kimun/specir/extraido.clj al .gitignore del proyecto si no está.
2. cli.py: specir extract kimun --store DIR --project DIR [--commit SHA]. Imprime cuántas proposiciones leyó, declaró y dejó pendientes, y la ruta.
3. docs/modelo/extraido-en-kimun.md: por qué (M2, m2c-borrador.md), qué escribe, y que impact todavía lee el store hasta M2c-2.
4. tests/extract/test_to_kimun.py, sin mocks, con kimun real y skip si no está (como tests/test_migrate.py):
   - Sobre el store del blog que ya usan las pruebas del plugin (kimun-plugin-specir/tests/fixtures/blog-store), copiado a tmp_path. Proyecto kimun temporal bajo git con el lock de specir/onto, sin readers.
   - Tras declare_extracted:
     - git status --porcelain del proyecto no muestra kimun/specir/extraido.clj;
     - declare read lo carga;
     - cada sujeto tiene wasGeneratedBy hacia la pasada.
   - Los hallazgos de shapes de kimun doctor en el proyecto (solo onto más extraido.clj) son los mismos (código, doc y forma) que en la copia del store con onto y readers. Se compara como hallazgos_shapes en migrate.sh.
   - Correrlo dos veces da el mismo archivo, sin duplicar proposiciones.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/extract/test_to_kimun.py

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación: lo extraído queda en kimun como declaraciones ignoradas por git, con su pasada en PROV, y el veredicto de shapes no cambia.

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
