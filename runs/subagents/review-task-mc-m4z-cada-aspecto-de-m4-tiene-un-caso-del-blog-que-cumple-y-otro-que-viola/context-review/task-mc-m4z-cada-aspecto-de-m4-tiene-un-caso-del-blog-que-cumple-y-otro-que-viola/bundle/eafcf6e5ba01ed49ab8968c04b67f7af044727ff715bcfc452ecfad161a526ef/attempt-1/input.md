FILE:desk/tasks/task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola.md
---
sldb:
  by: agent
  at: '2026-12-18T12:16:02Z'
  authority: generated
  via: create_document
id: task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- desk/drawer/plans/modelo-coherente/README.md
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-pattern-trabajar-en-kimun-plugin-specir
files:
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4z cada aspecto de M4 tiene un caso del blog que cumple y otro que viola

## Rationale

_Explain why this task exists or the business driver behind it._

El criterio de M4 (README del plan, fila M4) pide que cada aspecto tenga clases, relaciones, una forma, y un caso del blog que cumple y otro que viola. Las micros M4b, M4d, M4e, M4f, M4h y M4i probaron cada forma con casos sueltos declarados en el test, no con el blog (README del plan, sección Estado de M4). Esta es la fase final de la macro, y la hace sobre el store del blog que ya usa test_spec_verdict_over_an_sldb_store (tests/fixtures/blog-store del plugin). API y testeo quedan fuera porque esperan a kimun (Hydra y EARL).

## Goal

_Describe the concrete result this task must produce._

Un test del plugin carga el store del blog, le declara los hechos de cada aspecto sobre sus elementos reales, y comprueba que el veredicto de shapes da exactamente las violaciones esperadas: una por aspecto en el caso que viola, ninguna en el que cumple.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: tests/test_plugin.py (test nuevo). Si hace falta, un archivo de declaraciones de prueba bajo tests/fixtures/ (por ejemplo tests/fixtures/blog-aspects.clj). Fuera: cambiar formas u onto.clj (si una forma no se comporta como sus micros dijeron, se reporta), API y testeo.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. tests/test_plugin.py, test_each_aspect_over_the_blog, armado sobre _store_workspace (el store del blog bajo git) y _shape_findings. Los hechos se declaran con kimun declare add, como en los tests de aspecto, y nombran los elementos reales del blog: table-posts, policy-can-publish, op-post-publish, el handler, el control, la acción y la API de tests/fixtures/blog-store/specir/extracted.
2. Por aspecto, un caso que cumple y otro que viola. Los nombres de forma son los de onto.clj.
   - Dominio y herencia. Cumple: entity-post DomainEntity, persisted-in table-posts, con un atributo attr-title (of-entity entity-post). Viola: entity-draft DomainEntity subClassOf el handler del blog, lo que da EntitySpecializesAnEntity.
   - Arquitectura. Cumple: piece-backend y piece-frontend Piece, frontend depends-on backend. Viola: piece-legacy con (owl/deprecated piece-legacy true), y backend depends-on piece-legacy, lo que da NoDependencyOnADeprecatedPiece.
   - Datos y ETL. Cumple: op-post-publish ya writes table-posts (extraído), lo que no da WriteReachesStoredData; job-export DataJob con prov/used table-posts y prov/generated table-export (Table). Viola: job-roto DataJob con prov/used table-posts y sin prov/generated, lo que da DataJobProducesTables.
   - Políticas y negocio. Cumple: guideline-publicar Guideline con odrl/obligation rule-publicar, que tiene odrl/action y odrl/target op-post-publish. Viola: guideline-muda con odrl/prohibition rule-muda sin odrl/action, lo que da RuleNamesItsAction-Prohibition.
   - Estilo y componentes. Cumple: comp-button InterfaceComponent con uses-token token-primario (DesignToken en Tokens), e inst-publish InterfaceInstance instance-of comp-button. Viola: comp-sin-uso sin instancias, lo que da el Warning ComponentIsUsed.
   - Linting. Cumple: lint-c901 LintRule run-by piece-backend, con código "C901", nombrado por constraint-complejidad (checked-by-rule). Viola: lint-sin-linter, con código y nombrado por una Constraint, pero sin run-by, lo que da LintRuleIsRunByALinter.
3. Afirma el conjunto exacto de pares (doc, forma) de los hallazgos de las formas de M4. Los hallazgos de formas viejas se separan:
   - El shapes/Warning sobre el control, que ya afirma test_spec_verdict_over_an_sldb_store, sigue igual.
   - Los avisos de formas viejas sobre los elementos nuevos (por ejemplo EntityHasAttributes, o las de estado sobre los declarados) se listan en el reporte sin afirmarlos.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "each_aspect_over_the_blog or verdict"

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación. El test afirma una violación esperada por aspecto (seis) y ninguna de las formas de M4 sobre los casos que cumplen. test_spec_verdict_over_an_sldb_store sigue pasando sin cambios.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:desk/contexts/pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo.md
---
sldb:
  by: agent
  at: '2026-12-18T08:44:45Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- system:specir
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
---

# Guardrail: sin mocks ni datos fabricados; detenerse ante un bloqueo

## What

_Define the context or guardrail this pill carries._

El entregable no contiene mocks, stubs, constantes falsas, no-ops, datos fabricados ni atajos TODO. Las pruebas validan la salida real contra un store, fixture o golden real, no contra literales que duplican la respuesta esperada.

## Why

_Explain why this context matters for safe execution._

Un cierre verde con datos falsos oculta que la capacidad no existe; el valor de specIR es que el grafo refleje el sistema real.

## When

_Describe when an agent should apply this pill._

En toda tarea de código, durante la implementación y la validación.

## Where

_Name the files, surfaces, or scope this pill applies to._

src/specir/, tests/ y tests/fixtures/.

## How

_Describe the correct way to apply this guidance._

Las pruebas corren contra un store SLDB de prueba real y contra fixtures que son aplicaciones o specs reales. Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo.

## How Not

_Describe the shortcut or failure mode to avoid._

No simular SLDB, el SDK de MCP ni una aplicación de fixture; no escribir pruebas que solo comparan con un literal inline; no marcar como hecho algo que solo está esbozado.

FILE:desk/contexts/pill-pattern-trabajar-en-kimun-plugin-specir.md
---
sldb:
  by: agent
  at: '2026-12-18T08:46:29Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-pattern-trabajar-en-kimun-plugin-specir
status: active
summary: Dónde va cada cosa del plugin, con qué kimun se prueba y qué no compila.
# e.g., language:python, library:pydantic
tags:
- system:specir
- system:kimun
pointers: []
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: atom
---

# Pattern: trabajar en kimun-plugin-specir

## What

_Define the context or guardrail this pill carries._

La ontología, los lectores y las formas de specIR viven en kimun-plugin-specir (hermano de este repo: ../../kimun-plugins/kimun-plugin-specir). Es de specIR, así que sus tareas están en este desk.

## Why

_Explain why this context matters for safe execution._

Son comportamientos de kimun encontrados el 2026-12-17; redescubrirlos cuesta horas.

## When

_Describe when an agent should apply this pill._

En toda tarea que toque el plugin.

## Where

_Name the files, surfaces, or scope this pill applies to._

packages/specir/onto (clases, relaciones, formas), readers (lectura de stores de sldb), views (consultas), cli (comandos); tests/test_plugin.py y tests/fixtures/blog-store.

## How

_Describe the correct way to apply this guidance._

Probar con KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun pytest -q tests/test_plugin.py. Tras editar un paquete, python3 scripts/refresh_manifests.py y KIMUN_NO_RESIDENT=1 kimun pkg check --lean. El veredicto global es kimun doctor --format json, categoría shapes; el de un hecho es (operational-value id {:context "specir.onto"}). La severidad va en cada property shape. Una alternativa de rutas se escribe {sh/alternativePath [...]}; sh/or solo acepta formas con nombre.

## How Not

_Describe the shortcut or failure mode to avoid._

No usar el kimun de ~/.local/bin (2.0.0-alpha.1): no encuentra el validador SHACL. No pasar una relación como valor: son macros. No llamar a validate-shapes ni a operational-value desde un def-command: no están disponibles ahí. No repetir en Datalog una regla que ya es forma.

FILE:instruccion
Cold-bundle de la tarea task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
