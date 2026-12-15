"""specIR as a package of sldb: its declaration installed by `sldb.api.install_package`
(or by name, through the `sldb.plugins` entry point) leaves the same store as
`specir install`, a second installation changes nothing, and `sldb mcp` discovers
its extension without `--extension`.
"""

from __future__ import annotations

import subprocess
import sys
from collections import Counter
from importlib.metadata import entry_points
from pathlib import Path
from types import SimpleNamespace

import pytest
import sldb.api as api
from sldb.api.mcp import discover_extensions
from sldb.api.packages.discovery import discover_packages, normalize_plugin

from specir.install import SLDB_MODELS, install, package_declaration
from specir.models.domain import DOMAIN_MODELS
from specir.plugin import PLUGIN, register_mcp

MODELS_WITH_DOCUMENTS = ("RelationTypeDoc", "RuleDoc", "ViewDoc", "NotationDoc", "GlyphDoc", "LinkDoc", "PaletteDoc")


def inventory(root: Path) -> dict[str, dict]:
    """Every seeded document of a store, by `Model:name`, as its payload."""
    store = root / ".sldb"
    documents = {}
    for model in MODELS_WITH_DOCUMENTS:
        for row in api.select_documents(store, {"model": model}):
            documents[f"{model}:{row['name']}"] = api.serialize_document(api.runtime_document(store, None, f"{model}/{row['name']}"))["payload"]
    return documents


def markdown_files(root: Path) -> set[str]:
    return {str(path.relative_to(root)) for path in root.rglob("*.md") if ".sldb" not in path.parts}


@pytest.fixture(scope="module")
def declared() -> api.PackageDeclaration:
    return package_declaration()


@pytest.fixture(scope="module")
def package_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A bare project (no store yet) installed with only `install_package`."""
    root = tmp_path_factory.mktemp("package-store")
    api.install_package(root, package_declaration())
    return root


@pytest.fixture(scope="module")
def specir_store(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("specir-store")
    api.init_store(root)
    install(root / ".sldb")
    return root


def test_the_declaration_is_the_package_as_data(declared: api.PackageDeclaration) -> None:
    assert declared.name == "specir"
    assert [model.ref for model in declared.models] == [
        *[f"specir.models.domain:{model.__name__}" for model in DOMAIN_MODELS],
        "sldb.models.relation_doc:RelationDoc",
        "sldb.models.relation_type_doc:RelationTypeDoc",
        *SLDB_MODELS.values(),
        "specir.models.catalog_composition:CatalogCompositionDoc",
    ]
    # No builtin predicates: sldb seeds its builtin relation types itself on install.
    assert declared.predicates == {}
    by_model = Counter(seed.document["model"] for seed in declared.seeds if seed.document)
    # 16 own relation types + 17 notation relation types (incl. the builtin `contains` and
    # `references` a notation declares); the other builtin ones are sldb's, never seeds here.
    assert by_model == Counter(
        {"RelationTypeDoc": 33, "RuleDoc": 12, "ViewDoc": 3, "NotationDoc": 13, "GlyphDoc": 63, "LinkDoc": 48, "PaletteDoc": 1, "CatalogCompositionDoc": 1}
    )
    assert len(declared.seeds) == 174
    assert {seed.document["name"] for seed in declared.seeds if seed.document and seed.document["model"] == "NotationDoc"} == {
        "activity", "bpmn", "component", "component-view-matrix", "deployment", "ifml", "orca", "rings",
        "reflection", "specir-layers", "statechart", "uml-class", "uml-sequence",
    }
    # Where a notation declares a builtin relation (`contains`), the declaration carries only
    # the generic `if_missing` notation seed: `install_package`'s `init_relations` refreshes
    # it to sldb's builtin payload in the installed store (asserted against the inventory below).
    contains = next(seed for seed in declared.seeds if seed.document and seed.document["name"] == "reltype-contains")
    assert contains.mode == "if_missing"
    assert contains.document["payload"]["name"] == "contains"


def test_the_entry_point_discovers_the_declaration_and_the_extension() -> None:
    found = entry_points(group="sldb.plugins")
    mine = [entry for entry in found if entry.name == "specir"]
    assert mine and mine[0].value == "specir.plugin:PLUGIN"
    plugin = normalize_plugin("specir", PLUGIN)
    assert plugin.declaration == package_declaration()
    assert plugin.mcp_extension is register_mcp
    assert [p.name for p in discover_packages() if p.name == "specir"]
    assert register_mcp in discover_extensions()

    tools: list[str] = []

    class FakeServer:
        def add_tool(self, fn, annotations=None) -> None:
            tools.append(fn.__name__)

    register_mcp(FakeServer(), SimpleNamespace(store_path=Path("."), level=0))
    assert tools == ["specir_types", "specir_nodes", "specir_controls", "specir_rules", "specir_impact"]


@pytest.fixture(scope="module")
def package_inventory(package_store: Path) -> dict[str, dict]:
    return inventory(package_store)


@pytest.fixture(scope="module")
def specir_inventory(specir_store: Path) -> dict[str, dict]:
    return inventory(specir_store)


def test_install_package_leaves_the_same_store_as_specir_install(
    package_store: Path, specir_store: Path, package_inventory: dict[str, dict], specir_inventory: dict[str, dict]
) -> None:
    assert markdown_files(package_store) == markdown_files(specir_store)
    assert package_inventory == specir_inventory
    documents = package_inventory
    # 33 declared here + the builtin-only ones sldb seeded itself on install.
    assert sum(name.startswith("RelationTypeDoc:") for name in documents) == 46
    # `contains` arrived as a generic notation seed and sldb refreshed it to its builtin payload.
    contains = documents["RelationTypeDoc:reltype-contains"]
    assert contains["cardinality"] == "one_to_many" and contains["axis"] == "WHERE"
    assert sum(name.startswith("NotationDoc:") for name in documents) == 13
    assert (package_store / "sldb" / "relation_types" / "has_model.md").is_file()


def test_a_second_installation_changes_nothing(package_store: Path, specir_store: Path) -> None:
    again = api.install_package(package_store, package_declaration())
    assert again.changed is False
    assert again.models_added == [] and again.seeds_added == [] and again.seeds_updated == [] and again.seeds_conflicts == []
    report = install(specir_store / ".sldb")
    assert report.registered == [] and report.created == [] and report.conflicts == []
    assert len(report.present) == 174


def test_the_cli_installs_the_package_by_its_entry_point_name(tmp_path: Path, package_inventory: dict[str, dict]) -> None:
    sldb = Path(sys.executable).with_name("sldb")
    done = subprocess.run(
        [str(sldb), "stores", "install-package", "specir", "--store", str(tmp_path), "--apply"],
        capture_output=True, text=True, cwd=tmp_path,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.startswith("installed specir:")
    assert inventory(tmp_path) == package_inventory
