"""Un mmdc que no puede correr (sin Chrome, sin binario) no es un diagrama rechazado.

El `.mmd` se escribe antes de validar: si el motor mermaid no está disponible, la
salida queda en disco y se avisa `motor mermaid no disponible: <causa>; se escribió
<ruta>.mmd` con un código de salida propio (no el de un diagrama inválido). Un
diagrama que mmdc sí rechaza sigue siendo un error de diagrama rechazado.

Los casos usan un `mmdc` falso en `tmp_path` puesto primero en `PATH`.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from click.testing import CliRunner

from specir.cli import main
from specir.visual.commands import ENGINE_UNAVAILABLE_EXIT_CODE
from specir.visual.exceptions import RenderError
from specir.visual.lint_mermaid import MermaidLintError  # noqa: F401  (rechazo real)
from specir.visual.render_file import render_to_file

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "spec2viz" / "tests" / "fixtures"
SPEC = FIXTURES / "sequence.create-quotation.yml"
MMD_NAME = "sequence.create-quotation.mmd"


def _fake_mmdc(tmp_path: Path, body: str) -> None:
    script = tmp_path / "mmdc"
    script.write_text(body, encoding="utf-8")
    script.chmod(0o755)


def _prepend_path(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("SPECIR_MMDC", raising=False)
    monkeypatch.delenv("SPEC2VIZ_MMDC", raising=False)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ.get('PATH', '')}")


@pytest.mark.parametrize(
    "message",
    ["Error: Could not find Chrome (ver. 121.0.6167.85)", "Failed to launch the browser process"],
)
def test_mmdc_without_browser_writes_the_mmd_and_reports_engine_unavailable(tmp_path, monkeypatch, message):
    _fake_mmdc(tmp_path, f'#!/bin/sh\necho "{message}" >&2\nexit 1\n')
    _prepend_path(monkeypatch, tmp_path)
    out = tmp_path / "out"
    result = CliRunner().invoke(main, ["diagram", "render", str(SPEC), "--out", str(out), "--renderer", "mermaid"])
    mmd = out / MMD_NAME
    assert mmd.exists(), f"el .mmd debe escribirse aunque mmdc no pueda correr: {result.output}"
    assert result.exit_code == ENGINE_UNAVAILABLE_EXIT_CODE != 1, result.output
    assert "motor mermaid no disponible" in result.output, result.output
    assert str(mmd) in result.output, result.output
    assert "rejected the diagram" not in result.output, result.output


def test_mmdc_absent_reports_engine_unavailable_and_writes_the_mmd(tmp_path, monkeypatch):
    _prepend_path(monkeypatch, tmp_path)
    monkeypatch.setenv("PATH", str(tmp_path))  # solo un directorio vacío: ningún mmdc, aunque la máquina tenga uno
    out = tmp_path / "out"
    with pytest.raises(RenderError, match="motor mermaid no disponible"):
        render_to_file(SPEC, out=out, renderer="mermaid")
    assert (out / MMD_NAME).exists()


def test_mmdc_rejecting_the_diagram_is_still_a_diagram_error(tmp_path, monkeypatch):
    _fake_mmdc(tmp_path, '#!/bin/sh\necho "Parse error on line 2: Expecting ..." >&2\nexit 1\n')
    _prepend_path(monkeypatch, tmp_path)
    out = tmp_path / "out"
    result = CliRunner().invoke(main, ["diagram", "render", str(SPEC), "--out", str(out), "--renderer", "mermaid"])
    assert result.exit_code == 1, result.output
    assert "rejected the diagram" in result.output, result.output
    assert "no disponible" not in result.output, result.output
    assert (out / MMD_NAME).exists()
