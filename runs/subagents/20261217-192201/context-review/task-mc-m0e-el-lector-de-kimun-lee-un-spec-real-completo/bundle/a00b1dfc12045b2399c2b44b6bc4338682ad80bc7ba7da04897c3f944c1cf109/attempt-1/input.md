FILE:desk/tasks/task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo.md
---
sldb:
  by: agent
  at: '2026-12-17T19:21:14Z'
  authority: generated
  via: save_document_payload
id: task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo
status: draft
summary: ''
tags:
- topic:modelo-coherente
- system:kimun
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-pattern-trabajar-en-kimun-plugin-specir
- pill-guardrail-pruebas-por-nivel
- pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
files:
- tests/test_kimun_plugin_suite.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M0e el lector de kimun lee un spec real completo

## Rationale

_Explain why this task exists or the business driver behind it._

El primer spec real fuera de specIR (deskops, tarea C3) se lee a medias: kimun ve el tipo de cada documento y nada más. Ver desk/drawer/plans/modelo-coherente/primer-uso-real.md.

## Goal

_Describe the concrete result this task must produce._

kimun lee las propiedades, la entidad de cada estado o atributo y los contratos de aceptación de un store de sldb cuyo spec está en specir/ o en cualquier carpeta llamada spec/ (deskops lo tiene en desk/spec/).

## Scope

_State what is in scope and what is out of scope._

En el repo kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir desde la raíz de specIR), que es de specIR: packages/specir/readers, la relación of-entity en packages/specir/onto, tests/test_plugin.py y las dos líneas de README.md y AGENTS.md que cuentan las relaciones. Todo el código es Clojure, salvo el test. En specIR no se edita nada: tests/test_kimun_plugin_suite.py solo se corre. Fuera: los demás hallazgos de primer-uso-real.md (son M4) y los modelos de Python de specIR (src/specir/models).

## Implementation Path

_Outline the expected implementation route or affected surface._

Causas, comprobadas en packages/specir/readers/src/specir/readers.clj; la salida está en runs/repro/mc-m0e.log. (a) La lectura de documentos usa (files "specir/**/*.md"), y el spec de deskops está en desk/spec/. (b) read-node! no lee el campo entity de StateDoc y EntityAttributeDoc. (c) El mapa de Clojure model-classes traduce todo MaterializationContractDoc a specir.onto/AcceptanceContract, pero solo lo es el que una capacidad cita con accepted_by. Pasos: 1. Cambiar el patrón a (files "{specir,**/spec}/**/*.md"). No usar "**/*.md": con las 7.500 corridas de deskops la lectura pasa de 9 segundos a 7 minutos. Un documento es un nodo si su frontmatter trae la clave origen. Una relación fuera de specir/ se lee solo si su frontmatter trae attributes.origen no vacío. 2. En onto.clj: (relation of-entity "The state or the attribute is one of the domain entity (UML: a state of its machine, a property of its class)." {:kind :object}). 3. En read-node!, si el frontmatter trae entity (por ejemplo DomainEntityDoc:entity-task): (s/of-entity e (element v)), donde v es ese valor y element le quita el prefijo del modelo. No se usa has-attribute, porque sldb omite los campos vacíos y desde el documento no se distingue un atributo de un estado. 4. Quitar MaterializationContractDoc de model-classes y, en read-relation!, cuando el tipo es accepted_by, declarar (rdf/type b specir.onto/AcceptanceContract). 5. python3 scripts/refresh_manifests.py. 6. Test nuevo al final de tests/test_plugin.py de kimun-plugin-specir: usa _store_workspace y agrega en desk/spec/ una entidad, un estado y un atributo con entity, más una materialización que nadie cita y una relación ajena sin origen, inscritos en .sldb/store.yaml.

## Validation

_List the checks required before this task can close._

- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

## Done When

_Name the observable condition that makes the task complete._

El test nuevo muestra que el estado y el atributo de desk/spec quedan unidos a su entidad con of-entity, que el estado trae su origen, y que ni la materialización sin citar ni la relación ajena se leen. Leer el repo completo de deskops tarda menos de 20 segundos. Evidencia de cierre: tests/test_kimun_plugin_suite.py, el commit del plugin escrito como kimun-plugin-specir: seguido de su sha, y un MaterializationContractDoc con target_identity kimun-plugin-specir:tests/test_plugin.py.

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

FILE:desk/contexts/pill-pattern-trabajar-en-kimun-plugin-specir.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:27Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-pattern-trabajar-en-kimun-plugin-specir
status: active
summary: Dónde va cada cosa del plugin, con qué kimun se prueba y qué no compila.
# e.g., language:python, library:pydantic
tags:
- system:specir
- system:kimun
pointers: []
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

FILE:desk/contexts/pill-guardrail-pruebas-por-nivel.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-pruebas-por-nivel
status: active
summary: La micro corre solo su test; la suite completa corre una vez al cerrar la
  fase.
# e.g., language:python, library:pydantic
tags:
- topic:pruebas
pointers: []
---

# Guardrail: pruebas por nivel

## What

_Define the context or guardrail this pill carries._

Una microtarea valida con el archivo de test que toca. La suite completa corre una sola vez, en la integración de la fase.

## Why

_Explain why this context matters for safe execution._

El 2026-12-16 en antonia-lab cada micro corrió todo y en cinco horas se integraron 2 de 16 pantallas.

## When

_Describe when an agent should apply this pill._

Al redactar la Validation y al ejecutar una micro.

## Where

_Name the files, surfaces, or scope this pill applies to._

El campo Validation de las tareas y las fases del Board.

## How

_Describe the correct way to apply this guidance._

Correr el comando de Validation tal cual. Los tests de Python de specIR usan el Python de anaconda y PYTHONHASHSEED=0.

## How Not

_Describe the shortcut or failure mode to avoid._

No copiar en una micro el Done When de su macro. No correr la suite completa en una micro. No usar el .venv del repo: tiene un sldb viejo.

FILE:desk/contexts/pill-guardrail-primero-el-estandar-y-lo-que-ya-existe.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:38Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-primero-el-estandar-y-lo-que-ya-existe
status: active
summary: Antes de inventar un término se busca en los estándares que kimun compila;
  de otras herramientas se toma lo bueno.
# e.g., language:python, library:pydantic
tags:
- system:specir
- topic:estandares
pointers: []
---

# Guardrail: primero el estándar y lo que ya existe

## What

_Define the context or guardrail this pill carries._

Cada término nuevo sale de un estándar si hay uno. De una herramienta externa se toman sus contratos y formatos, sin depender de ella entera.

## Why

_Explain why this context matters for safe execution._

Decisiones de JP: ontología primero con estándares W3C (2026-12-14), robar y no imitar (2026-12-17), Hydra para describir APIs (2026-12-17).

## When

_Describe when an agent should apply this pill._

Al nombrar una clase, una relación o un estado.

## Where

_Name the files, surfaces, or scope this pill applies to._

kimun docs/v2/17-estandares.md (qué estándar cumple cada rol) y resources/kimun/vocab (compilados); docs/modelo/README.md §4 de specIR (estándar por aspecto).

## How

_Describe the correct way to apply this guidance._

Buscar el rol en el manual de kimun; si el estándar está compilado, usar su término o declarar una correspondencia skos. Si falta, pedirlo por el inbox de kimun.

## How Not

_Describe the shortcut or failure mode to avoid._

No inventar un término que PROV-O, SHACL, SKOS, SCXML, ODRL, Web Annotation o Hydra ya tienen. No compilar una copia propia de un vocabulario.

FILE:desk/contexts/pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo.md
---
sldb:
  by: agent
  at: '2026-11-12T01:22:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- workspace:desk
- system:specir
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

FILE:tests/test_kimun_plugin_suite.py
"""The suite of kimun-plugin-specir, specIR's own plugin in its own repository, run from here.

deskops only takes a `.py` under this repository's `tests/` as test evidence, so a task whose
code lives in the plugin closes with this file. It skips where the plugin or kimun is not
checked out (specIR's CI has neither); a kimun that is there but broken fails the test.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

PROJECTS = Path(__file__).resolve().parents[3]
PLUGIN = PROJECTS / "kimun-plugins" / "kimun-plugin-specir"


def test_the_suite_of_the_kimun_plugin_passes() -> None:
    run_foreign_suite = pytest.importorskip("deskops.testing.foreign_suites").run_foreign_suite
    kimun = Path(os.environ.get("KIMUN_BIN") or PROJECTS / "kimun" / "bin" / "kimun")
    for needed in (PLUGIN, kimun):
        if not needed.exists():
            pytest.skip(f"not checked out here: {needed}")
    run_foreign_suite(
        [sys.executable, "-m", "pytest", "-q", "tests/test_plugin.py"],
        cwd=PLUGIN,
        env={**os.environ, "KIMUN_BIN": str(kimun)},
    )

FILE:instruccion
Cold-bundle de la tarea task-mc-m0e-el-lector-de-kimun-lee-un-spec-real-completo: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py
- cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean
- PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py

