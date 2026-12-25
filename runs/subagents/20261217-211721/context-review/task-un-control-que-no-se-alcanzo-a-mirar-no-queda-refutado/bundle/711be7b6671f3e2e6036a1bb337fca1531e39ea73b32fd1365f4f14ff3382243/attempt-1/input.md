FILE:desk/tasks/task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado.md
---
sldb:
  by: agent
  at: '2026-12-17T21:16:38Z'
  authority: generated
  via: create_document
id: task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado
status: draft
summary: ''
tags:
- topic:ui-model
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- src/specir/extract/control_check.py
- tests/extract/test_control_check_playwright.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# un control que no se alcanzo a mirar no queda refutado

## Rationale

_Explain why this task exists or the business driver behind it._

El chequeo con Playwright escribe refutado en el spec cuando la página tarda o el navegador se cae, aunque el control esté. Es evidencia falsa, y es el único fallo que queda de la suite completa (T7).

## Goal

_Describe the concrete result this task must produce._

refutado se escribe solo si se miró la página y el control no está.

## Scope

_State what is in scope and what is out of scope._

La función _found de src/specir/extract/control_check.py y tests/extract/test_control_check_playwright.py. Fuera: subir el timeout_ms de los tests, y cambiar check_controls o los modelos.

## Implementation Path

_Outline the expected implementation route or affected surface._

La reproducción está en runs/repro/ui-t7-control-refutado.log. En _found, wait_for está dentro de un try que convierte cualquier excepción en False. 1. Atrapar solo TimeoutError de playwright.sync_api, importada dentro de la función, porque Playwright es un extra opcional. 2. Si se acaba el tiempo no responder False: seguir a return locator.count() > 0, que mira la página una vez más sin esperar. 3. Cualquier otra excepción, como una página cerrada, se deja subir. check_controls busca todos los controles antes de escribir, así que en ese caso no escribe nada; no hay que cambiarla. 4. Dos tests nuevos en tests/extract/test_control_check_playwright.py, con una página abierta con Chromium sobre el HTML de PAGE: con timeout_ms=0.01, evaluate_page encuentra publish-button y no encuentra ghost; con la página cerrada, evaluate_page lanza una excepción en vez de responder False.

## Validation

_List the checks required before this task can close._

- en robocop2, que tiene Chromium: PYTHONPATH=$PWD/src ../.venv/bin/python -m pytest -q -p no:cacheprovider tests/extract/test_control_check_playwright.py

## Done When

_Name the observable condition that makes the task complete._

Los dos tests nuevos fallan con el código anterior y pasan con el nuevo, y los tres que ya estaban pasan.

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

FILE:src/specir/extract/control_check.py
"""Checking the controls of a store against the page they render on, with Playwright.

`check_controls(store, url)` opens `url` in headless Chromium, looks up every
`InterfaceControlDoc` that carries a locator (`test_id`, or `accessible_name` narrowed by
its `role`) and writes the outcome into the control's verification fields: `verificado`
when the page has it, `refutado` when it does not, both with `verificado_por`
`check:playwright-control-locator` and the lookup as `evidencia`. A control without a
locator is not looked up and is not touched.

Playwright is an optional extra (`specir[playwright]`); without it the check raises
`ImportError` naming it, and nothing is written.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import sldb.api as api

from specir.extract.control_locator import describe_locator, has_locator, locator_counts
from specir.install import package_pythonpath

#: Who verified a control when the Playwright check found (or missed) it on the page.
CHECKER = "check:playwright-control-locator"


@dataclass
class ControlCheckReport:
    """The outcome of a Playwright check: export ids verified, refuted and left alone
    (no locator), and the page they were looked up on."""

    url: str = ""
    verified: list[str] = field(default_factory=list)
    refuted: list[str] = field(default_factory=list)
    without_locator: list[str] = field(default_factory=list)

    @property
    def with_locator(self) -> int:
        return len(self.verified) + len(self.refuted)


def playwright_locator(page: Any, fields: dict[str, Any]) -> Any:
    """The Playwright locator of a control: `get_by_test_id` when it has one, else
    `get_by_role(role, name=accessible_name)` when it has a role, else the accessible
    name as an `aria-label`/`title` attribute lookup."""
    if fields.get("test_id"):
        return page.get_by_test_id(fields["test_id"])
    name = fields.get("accessible_name")
    if fields.get("role"):
        return page.get_by_role(fields["role"], name=name)
    return page.locator(f'[aria-label="{name}"], [title="{name}"]')


def _found(page: Any, fields: dict[str, Any], timeout_ms: int) -> bool:
    locator = playwright_locator(page, fields)
    try:
        locator.first.wait_for(state="attached", timeout=timeout_ms)
    except Exception:
        return False
    return locator.count() > 0


def _substitute(name: str) -> str:
    return name.replace("\\", "\\\\").replace('"', '\\"')


def evaluate_page(page: Any, controls: list[tuple[str, dict[str, Any]]], timeout_ms: int = 2000) -> dict[str, bool]:
    """{export_id: found} of the given (export_id, payload) controls on an open page."""
    # Attribute values with a double quote would break the CSS fallback selector; escape them.
    out = {}
    for export_id, fields in controls:
        safe = dict(fields)
        if safe.get("accessible_name") and not safe.get("test_id") and not safe.get("role"):
            safe["accessible_name"] = _substitute(safe["accessible_name"])
        out[export_id] = _found(page, safe, timeout_ms)
    return out


def store_locator_counts(store: str | Path, pythonpath: str | None = None) -> tuple[int, int]:
    """(with, without) a locator among the InterfaceControlDoc of a store."""
    docs = api.load_runtime_documents(Path(store), pythonpath or package_pythonpath())
    return locator_counts([d.payload for d in docs if d.model_name == "InterfaceControlDoc"])


def check_controls(store: str | Path, url: str, pythonpath: str | None = None, timeout_ms: int = 2000) -> ControlCheckReport:
    """Open `url` in headless Chromium, look up each control of `store` that has a locator
    and write `verificado`/`refutado` (with this checker and the lookup as evidence) into
    the ones looked up. Controls without a locator are reported and left untouched."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise ImportError("el chequeo de controles necesita Playwright: instala specir[playwright]") from error
    store_path = Path(store)
    pythonpath = pythonpath or package_pythonpath()
    controls = [(d.name, d.payload) for d in api.load_runtime_documents(store_path, pythonpath) if d.model_name == "InterfaceControlDoc"]
    report = ControlCheckReport(url=url)
    looked: list[tuple[str, dict[str, Any]]] = []
    for name, payload in controls:
        export_id = f"InterfaceControlDoc:{name}"
        if has_locator(payload):
            looked.append((export_id, payload))
        else:
            report.without_locator.append(export_id)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(url, wait_until="domcontentloaded")
            found = evaluate_page(page, looked, timeout_ms)
        finally:
            browser.close()
    changes = []
    for export_id, payload in looked:
        name = export_id.split(":", 1)[1]
        hit = found[export_id]
        (report.verified if hit else report.refuted).append(export_id)
        updated = {
            **payload,
            "verificacion": "verificado" if hit else "refutado",
            "verificado_por": CHECKER,
            "evidencia": f"Playwright (chromium headless) en {url}: {describe_locator(payload)} -> {'encontrado' if hit else 'no encontrado'}",
        }
        changes.append({"action": "update", "id": name, "payload": updated})
    if changes:
        api.apply_batch(store_path, changes, pythonpath)
    return report

FILE:tests/extract/test_control_check_playwright.py
"""The Playwright check of the controls with a locator: against a minimal page it marks
each found control `verificado` and each missing one `refutado` in its verification
fields, and does not touch the controls without a locator. Skipped when Playwright or
its headless Chromium is not installed (`specir[playwright]`)."""

from __future__ import annotations

from pathlib import Path

import pytest

from extraction import documents, new_project

pytest.importorskip("playwright", reason="Playwright not installed (extra specir[playwright])")

from specir.extract.control_check import CHECKER, check_controls  # noqa: E402

TSX = """\
export function Controls() {
  const a = () => {};
  const b = () => {};
  const c = () => {};
  const d = () => {};
  return (
    <div>
      <button data-testid="publish-button" aria-label="Publicar" onClick={a}>Publicar</button>
      <button aria-label="Solo nombre" onClick={b}>Solo</button>
      <button data-testid="ghost" onClick={c}>Ghost</button>
      <button onClick={d}>Plain</button>
    </div>
  );
}
"""

PAGE = """\
<!doctype html><html><body>
<button data-testid="publish-button" aria-label="Publicar">Publicar</button>
<button role="button" aria-label="Solo nombre">Solo</button>
</body></html>
"""


@pytest.fixture(scope="module")
def checked(tmp_path_factory: pytest.TempPathFactory):
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            playwright.chromium.launch().close()
    except Exception as error:  # chromium binary missing: the check cannot run here
        pytest.skip(f"headless Chromium of Playwright not available: {error}")
    from specir.extract import extract_frontend

    base = tmp_path_factory.mktemp("graded")
    root = new_project(base / "p")
    src = root / "frontend" / "src"
    src.mkdir(parents=True)
    (src / "Controls.tsx").write_text(TSX, encoding="utf-8")
    extract_frontend(root)
    page = base / "page.html"
    page.write_text(PAGE, encoding="utf-8")
    report = check_controls(root / ".sldb", page.as_uri(), timeout_ms=300)
    return root, report


def _controls(root: Path) -> dict[str, dict]:
    return {f"{d.name}": d.payload for d in documents(root).values() if d.model_name == "InterfaceControlDoc"}


def test_found_controls_are_verified_and_the_missing_one_refuted(checked) -> None:
    root, report = checked
    controls = _controls(root)
    by_test_id = {p.get("test_id"): (name, p) for name, p in controls.items()}
    assert by_test_id["publish-button"][1]["verificacion"] == "verificado"
    assert by_test_id["ghost"][1]["verificacion"] == "refutado"
    by_name = {p.get("accessible_name"): p for p in controls.values()}
    assert by_name["Solo nombre"]["verificacion"] == "verificado"
    assert (len(report.verified), len(report.refuted)) == (2, 1)
    assert len(report.without_locator) == 1


def test_the_verification_names_the_checker_and_the_lookup(checked) -> None:
    root, _ = checked
    for payload in _controls(root).values():
        if payload["verificacion"] == "sin_verificar":
            continue
        assert payload["verificado_por"] == CHECKER
        assert "Playwright" in payload["evidencia"] and "encontrado" in payload["evidencia"]


def test_a_control_without_a_locator_is_not_touched(checked) -> None:
    root, report = checked
    (plain_id,) = report.without_locator
    plain = _controls(root)[plain_id.split(":", 1)[1]]
    assert plain["verificacion"] == "sin_verificar" and not plain.get("verificado_por") and not plain.get("evidencia")
    assert plain.get("test_id") is None and plain.get("accessible_name") is None

FILE:instruccion
Cold-bundle de la tarea task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- en robocop2, que tiene Chromium: PYTHONPATH=$PWD/src ../.venv/bin/python -m pytest -q -p no:cacheprovider tests/extract/test_control_check_playwright.py

