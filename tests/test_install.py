"""`specir.install` seeds the notations specIR owns (the eight UML ones, `specir-layers`, `ifml` and `orca`)
in a new store, like the relation types and the rules: managed SLDB document seeds, idempotently."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import sldb.api as api

from specir.install import install, notation_paths, owned_notations

UML_NOTATIONS = ["activity", "component", "component-view-matrix", "deployment", "reflection", "statechart", "uml-class", "uml-sequence"]
ALL_NOTATIONS = sorted([*UML_NOTATIONS, "specir-layers", "bpmn", "ifml", "orca", "rings"])


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from sldb.api import init_store

    root = tmp_path_factory.mktemp("install-store")
    init_store(root)
    return root


def cli(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(Path(sys.executable).with_name("sldb")), *args, "--store", ".sldb"], cwd=root, capture_output=True, text=True)


def test_owned_notations_are_the_eight_uml_and_layers() -> None:
    assert {p.stem for p in notation_paths()} == {*UML_NOTATIONS, "specir-layers", "bpmn", "ifml", "orca", "rings"}
    assert sorted(n.name for n in owned_notations()) == ALL_NOTATIONS


def test_install_seeds_the_layers_notation(project: Path) -> None:
    report = install(project / ".sldb")
    assert report.notations == ALL_NOTATIONS
    assert not report.conflicts
    notation_dir = project / "sldb" / "notations" / "specir-layers"
    assert (notation_dir / "notation.md").is_file()
    assert len(list((notation_dir / "glyphs").glob("*.md"))) == 11
    assert len(list((notation_dir / "links").glob("*.md"))) == 11
    for name in [*UML_NOTATIONS, "bpmn"]:
        seeded = project / "sldb" / "notations" / name
        assert (seeded / "notation.md").is_file(), name
        assert list((seeded / "glyphs").glob("*.md")), name


def test_sldb_validates_and_lists_the_seeded_notation(project: Path) -> None:
    install(project / ".sldb")  # on its own: under xdist the test that seeds may run in another worker
    listed = cli(project, "notations", "list")
    assert listed.returncode == 0, listed.stderr
    for name in ALL_NOTATIONS:
        assert f"NotationDoc:{name}" in listed.stdout, name
    for name in ALL_NOTATIONS:
        done = cli(project, "notations", "validate", name)
        assert done.returncode == 0, f"{name}: {done.stdout} {done.stderr}"


def test_visual_fixtures_validate_against_the_specir_spec_classes() -> None:
    from sldb.api import load_spec, validate_spec

    root = Path(__file__).resolve().parent / "visual" / "fixtures" / "spec2viz"
    files = [p for base in (root / "tests" / "fixtures", root / "examples") for p in sorted(base.rglob("*.yml")) if "invalid" not in p.parts and "schema" not in str(p)]
    assert files
    for path in files:
        validate_spec(load_spec(path))


def test_install_twice_changes_nothing(project: Path) -> None:
    install(project / ".sldb")
    before = {str(p): p.read_bytes() for p in (project / "sldb").rglob("*.md")}
    again = install(project / ".sldb")
    assert again.registered == [] and not again.created and not again.conflicts
    assert again.notations == ALL_NOTATIONS
    assert {str(p): p.read_bytes() for p in (project / "sldb").rglob("*.md")} == before


@pytest.mark.parametrize("ref", ["deskops.core.models:MaterializationContractDoc", "deskops.models:MaterializationContractDoc"])
def test_install_keeps_the_path_a_store_already_declares(tmp_path: Path, ref: str) -> None:
    store = tmp_path / ".sldb"
    api.init_store(tmp_path)
    declaration = api.load_store_declaration(store)
    declaration.models.append({"name": "MaterializationContractDoc", "model_ref": ref})
    api.save_store_declaration(store, declaration)
    assert install(store).conflicts == []
    models = api.load_store_declaration(store).models
    assert [m["model_ref"] for m in models if m["name"] == "MaterializationContractDoc"] == [ref]
