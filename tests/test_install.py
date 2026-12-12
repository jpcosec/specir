"""`specir.install` seeds the layers notation (`specir-layers`) in a new store, like the relation
types and the rules: as managed SLDB document seeds, idempotently."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from specir.install import install


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from sldb.api import init_store

    root = tmp_path_factory.mktemp("install-store")
    init_store(root)
    return root


def cli(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(Path(sys.executable).with_name("sldb")), *args, "--store", ".sldb"], cwd=root, capture_output=True, text=True)


def test_install_seeds_the_layers_notation(project: Path) -> None:
    report = install(project / ".sldb")
    assert report.notations == ["specir-layers"]
    assert not report.conflicts
    notation_dir = project / "sldb" / "notations" / "specir-layers"
    assert (notation_dir / "notation.md").is_file()
    assert len(list((notation_dir / "glyphs").glob("*.md"))) == 11
    assert len(list((notation_dir / "links").glob("*.md"))) == 11


def test_sldb_validates_and_lists_the_seeded_notation(project: Path) -> None:
    listed = cli(project, "notations", "list")
    assert listed.returncode == 0, listed.stderr
    assert "NotationDoc:specir-layers" in listed.stdout
    done = cli(project, "notations", "validate", "specir-layers")
    assert done.returncode == 0, done.stdout + done.stderr


def test_install_twice_changes_nothing(project: Path) -> None:
    install(project / ".sldb")
    before = {str(p): p.read_bytes() for p in (project / "sldb").rglob("*.md")}
    again = install(project / ".sldb")
    assert again.registered == [] and not again.created and not again.conflicts
    assert {str(p): p.read_bytes() for p in (project / "sldb").rglob("*.md")} == before
