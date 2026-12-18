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

import contextlib

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sldb.api import doc_node_id, normalize_address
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
    """Whether the page has the control. Running out of time is not an answer, so the page is
    looked at once more; any other failure (a closed page, a dead browser) is raised, because
    a page nobody could look at refutes nothing."""
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    locator = playwright_locator(page, fields)
    with contextlib.suppress(PlaywrightTimeout):
        locator.first.wait_for(state="attached", timeout=timeout_ms)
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
        export_id = doc_node_id(f"InterfaceControlDoc:{name}")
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
        name = normalize_address(export_id).document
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
