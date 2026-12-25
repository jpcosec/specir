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

FILE:instruccion
Revisión en frío preflight de la tarea task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola. Reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
