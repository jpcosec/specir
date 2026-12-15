"""Resources that specIR packages, and spec2viz's packaging examples over its fixtures.

- specIR's data (`data/*.yaml`, `data/notations/*.yml`) is package data: the installed
  package reads it and a wheel built from the project carries it. (The visual layer's
  catalog templates left with the retired catalog page (the former catalog page package).)
- `test_examples_render_successfully` of spec2viz's `tests/test_packaging.py`, over the same
  examples (`fixtures/spec2viz/examples/`)."""

from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from importlib.resources import files
from pathlib import Path

import pytest

from specir.visual.render_file import render_to_file


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PROJECT = HERE.parents[1]
CORPUS = HERE / "fixtures" / "spec2viz"
FIXTURES = CORPUS / "tests" / "fixtures"
EXAMPLES = CORPUS / "examples"
RESOURCES = ("data/relation_types.yaml", "data/notations/component.yml")


def _resource(rel: str):
    return files("specir").joinpath(*rel.split("/"))


def test_the_installed_package_reads_its_resources():
    for rel in RESOURCES:
        assert _resource(rel).is_file(), rel
        assert _resource(rel).read_bytes(), rel


@pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed: no backend to build the wheel")
def test_a_wheel_of_the_project_carries_the_resources(tmp_path):
    """The package data is declared (pyproject.toml), not only present in the source tree."""
    project = tmp_path / "project"
    project.mkdir()
    shutil.copy(PROJECT / "pyproject.toml", project / "pyproject.toml")
    shutil.copytree(PROJECT / "src" / "specir", project / "src" / "specir", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    result = subprocess.run(
        ["uv", "build", "--wheel", "--offline", "--out-dir", str(tmp_path / "dist"), str(project)],
        capture_output=True, text=True, timeout=300,
    )
    assert result.returncode == 0, result.stderr[-800:]
    wheel = next((tmp_path / "dist").glob("specir-*.whl"))
    names = set(zipfile.ZipFile(wheel).namelist())
    for rel in RESOURCES:
        assert f"specir/{rel}" in names, rel


# ── tests/test_packaging.py ─────────────────────────────────────────────────────────────────────


def test_examples_render_successfully(tmp_path):
    example_paths = [
        path
        for path in sorted(EXAMPLES.glob("**/*.yml"))
        if "/catalog/" not in path.as_posix() and path.name not in {"project.yml", "vistas.yml"}
    ]

    assert example_paths

    for example_path in example_paths:
        output_path = render_to_file(example_path, out=tmp_path)
        assert output_path.exists(), f"missing output for {example_path}"
