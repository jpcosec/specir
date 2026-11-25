"""`specir.install` seeds the eight UML notations specIR owns in a new store."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from specir.install import install
from specir.visual.notation_style import DEFAULT_NOTATIONS, builtin_notations

NOTATIONS = sorted(DEFAULT_NOTATIONS.values())


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from sldb.api import init_store

    root = tmp_path_factory.mktemp("install-store")
    init_store(root)
    return root


def cli(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(Path(sys.executable).with_name("sldb")), *args, "--store", ".sldb"], cwd=root, capture_output=True, text=True)


def test_specir_brings_the_eight_notations() -> None:
    assert sorted(builtin_notations()) == NOTATIONS and len(NOTATIONS) == 8


def test_install_registers_every_notation_and_sldb_validates_them(project: Path) -> None:
    report = install(project / ".sldb")
    assert sorted(report.notations) == NOTATIONS
    listed = cli(project, "notations", "list")
    assert listed.returncode == 0, listed.stderr
    for name in NOTATIONS:
        assert name in listed.stdout
        done = cli(project, "notations", "validate", name)
        assert done.returncode == 0, done.stdout + done.stderr
        assert (project / "sldb" / "notations" / name / "notation.md").is_file()


def test_install_twice_changes_nothing(project: Path) -> None:
    install(project / ".sldb")
    before = {str(p): p.read_bytes() for p in (project / "sldb").rglob("*.md")}
    again = install(project / ".sldb")
    assert again.registered == [] and not again.created and not again.conflicts
    assert {str(p): p.read_bytes() for p in (project / "sldb").rglob("*.md")} == before
