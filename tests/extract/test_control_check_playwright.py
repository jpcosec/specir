"""The Playwright check of the controls with a locator: against a minimal page it marks
each found control `verificado` and each missing one `refutado` in its verification
fields, and does not touch the controls without a locator. Skipped when Playwright or
its headless Chromium is not installed (`specir[playwright]`)."""

from __future__ import annotations

from sldb.api import normalize_address
from pathlib import Path

import pytest

from extraction import documents, new_project

pytest.importorskip("playwright", reason="Playwright not installed (extra specir[playwright])")

from specir.extract.control_check import CHECKER, check_controls, evaluate_page  # noqa: E402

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
    plain = _controls(root)[normalize_address(plain_id).document]
    assert plain["verificacion"] == "sin_verificar" and not plain.get("verificado_por") and not plain.get("evidencia")
    assert plain.get("test_id") is None and plain.get("accessible_name") is None


@pytest.fixture()
def page(checked, tmp_path: Path):  # `checked` skips when Chromium is missing
    from playwright.sync_api import sync_playwright

    html = tmp_path / "page.html"
    html.write_text(PAGE, encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        opened = browser.new_page()
        opened.goto(html.as_uri(), wait_until="domcontentloaded")
        yield opened
        browser.close()


CONTROLS = [("there", {"test_id": "publish-button"}), ("missing", {"test_id": "ghost"})]


def test_running_out_of_time_does_not_refute_a_control_that_is_there(page) -> None:
    assert evaluate_page(page, CONTROLS, timeout_ms=0.01) == {"there": True, "missing": False}


def test_a_page_that_cannot_be_looked_at_refutes_nothing(page) -> None:
    page.close()
    with pytest.raises(Exception, match="closed"):
        evaluate_page(page, CONTROLS, timeout_ms=300)
