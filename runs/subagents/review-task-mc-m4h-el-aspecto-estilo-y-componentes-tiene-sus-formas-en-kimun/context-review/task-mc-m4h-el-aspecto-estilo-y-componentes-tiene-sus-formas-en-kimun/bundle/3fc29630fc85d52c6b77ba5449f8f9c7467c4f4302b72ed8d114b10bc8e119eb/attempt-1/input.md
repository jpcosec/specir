FILE:desk/tasks/task-mc-m4h-el-aspecto-estilo-y-componentes-tiene-sus-formas-en-kimun.md
---
sldb:
  by: agent
  at: '2026-12-18T11:58:02Z'
  authority: generated
  via: save_document_payload
id: task-mc-m4h-el-aspecto-estilo-y-componentes-tiene-sus-formas-en-kimun
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m4-todos-los-aspectos
- task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-pattern-trabajar-en-kimun-plugin-specir
files:
- kimun-plugin-specir:packages/specir/onto/src/specir/onto.clj
- kimun-plugin-specir:packages/specir/onto/pkg.edn
- kimun-plugin-specir:tests/test_plugin.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M4h el aspecto estilo y componentes tiene sus formas en kimun

## Rationale

_Explain why this task exists or the business driver behind it._

M4 modela todos los aspectos (task-mc-m4-todos-los-aspectos), en serie sobre la ontología: van dominio (M4b), arquitectura (M4d), datos (M4e) y políticas (M4f). Sigue estilo y componentes. El workspace ya decide así el estilo: en graph_ui, un look nuevo es un skins/<nombre>.css con los mismos tokens (AGENTS.md del workspace). El W3C no tiene una ontología de estilo. Su Design Tokens Community Group define el formato de un token (nombre, $type, $value), y es un borrador de Community Group, como Hydra. Por la regla del W3C (decisiones.md, 2026-12-18), un token es un skos:Concept de un esquema de tokens, y un skin es un conjunto de valores, uno por token. Los componentes ya existen (InterfaceComponent, InterfaceInstance, instance-of, con la forma InstanceIsOfAComponent); falta que la biblioteca no tenga componentes muertos y que el estilo pase por tokens.

## Goal

_Describe the concrete result this task must produce._

La ontología de kimun-plugin-specir dice qué es un estilo y una biblioteca de componentes bien formados, con formas SHACL. Un test del plugin arma un caso que cumple y otro que viola cada forma nueva.

## Scope

_State what is in scope and what is out of scope._

kimun-plugin-specir: packages/specir/onto/src/specir/onto.clj, packages/specir/onto/pkg.edn (a mano: :provides :shapes; luego scripts/refresh_manifests.py desde la raíz del plugin) y tests/test_plugin.py. Fuera: leer CSS de graph_ui (es un extractor, va en otra micro), los demás aspectos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1. onto.clj, junto a InterfaceComponent:
   - Clase specir.onto/DesignToken: rdfs/subClassOf skos/Concept y SpecElement. rdfs/comment: un valor de diseño con nombre (color, espacio, tipo), según el formato del Design Tokens Community Group del W3C; todos los tokens están en el esquema specir.onto/Tokens (skos/inScheme).
   - (rdf/type specir.onto/Tokens skos/ConceptScheme).
   - Clase specir.onto/Skin (SpecElement): un look; da un valor a cada token.
   - Clase specir.onto/TokenValue (SpecElement): el valor de un token en un skin.
   - Relaciones nuevas: value-of (TokenValue -> DesignToken), in-skin (TokenValue -> Skin), uses-token (InterfaceComponent -> DesignToken). Cada una con su comentario, como las demás (relation ... {:kind :object}). value literal: usar rdf/value.
   - (sh/NodeShape specir.onto/TokenIsInTheScheme): targetClass DesignToken, path skos/inScheme, sh/hasValue specir.onto/Tokens.
   - (sh/NodeShape specir.onto/TokenValueIsComplete): targetClass TokenValue; value-of minCount 1 maxCount 1 sh/class DesignToken; in-skin minCount 1 maxCount 1 sh/class Skin; rdf/value minCount 1.
   - (sh/NodeShape specir.onto/ComponentStylesWithTokens): targetClass InterfaceComponent, path uses-token, sh/class DesignToken.
   - (sh/NodeShape specir.onto/ComponentIsUsed): targetClass InterfaceComponent, path sh/inversePath instance-of, minCount 1, severidad Warning en la propiedad (no en el NodeShape; M4f vio que kimun no aplica la severidad del NodeShape). Es el mismo patrón que PolicyGovernsSomething.
2. pkg.edn: las cuatro formas en :provides :shapes.
3. tests/test_plugin.py, test_style_and_components_aspect, armado como test_policies_and_business_aspect (filtro por nombre de forma):
   - Cumple: token-color-fondo DesignToken en Tokens; skin-claro Skin; tv-1 TokenValue (value-of token-color-fondo, in-skin skin-claro, rdf/value "#ffffff"); comp-boton InterfaceComponent con uses-token token-color-fondo; inst-boton InterfaceInstance con instance-of comp-boton.
   - Viola: token-suelto sin inScheme (Violation TokenIsInTheScheme); tv-roto sin in-skin (Violation TokenValueIsComplete); comp-raro con uses-token a un Handler (Violation ComponentStylesWithTokens); comp-muerto sin instancias (Warning ComponentIsUsed).
   - Si test_each_knowledge_group_has_its_class u otro test existente declara un InterfaceComponent sin instancia y empieza a avisar, se agrega la instancia a sus datos, sin tocar sus aserciones, y se reporta (como M4f hizo con la guía).
4. kimun pkg check --lean --format json con "ok": true.

## Validation

_List the checks required before this task can close._

- cd /home/jp/proyectos/kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py -k "style_and_components or knowledge or verdict"

## Done When

_Name the observable condition that makes the task complete._

Pasa la validación, pkg check --lean da ok, cada forma nueva tiene un caso que cumple y otro que viola, y test_spec_verdict_over_an_sldb_store sigue pasando sin cambios.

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
Cold-bundle de la tarea task-mc-m4h-el-aspecto-estilo-y-componentes-tiene-sus-formas-en-kimun: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
