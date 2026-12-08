"""Compile `specIR` Kimun packages (`specir/onto` Ring 1 and `specir/views` Ring 3) cleanly."""

from __future__ import annotations

import hashlib
import inspect
import json
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SLDB_KIMUN_SRC = REPO_ROOT.parent / "sldb-wt-kimun" / "src"

if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))
if SLDB_KIMUN_SRC.is_dir() and str(SLDB_KIMUN_SRC) not in sys.path:
    sys.path.insert(0, str(SLDB_KIMUN_SRC))

import specir.models.domain as specir_models_mod  # noqa: E402
from sldb.models import StructuredNLDoc  # noqa: E402
from sldb.models.kimun_compiler import (  # noqa: E402
    CompiledPackage,
    compile_models_to_package,
    write_compiled_package,
)


def discover_specir_models() -> list[type[StructuredNLDoc]]:
    """Return all `StructuredNLDoc` subclasses exported by `specir.models.domain` sorted by name."""
    classes: set[type[StructuredNLDoc]] = set()
    for name in dir(specir_models_mod):
        obj = getattr(specir_models_mod, name)
        if inspect.isclass(obj) and issubclass(obj, StructuredNLDoc) and obj is not StructuredNLDoc:
            classes.add(obj)
    return sorted(classes, key=lambda c: c.__name__)


def load_specir_relation_types() -> list[tuple[str, str, str]]:
    """Load canonical specIR relation types from `src/specir/data/relation_types.yaml`."""
    raw = yaml.safe_load((REPO_ROOT / "src" / "specir" / "data" / "relation_types.yaml").read_text(encoding="utf-8"))
    out: list[tuple[str, str, str]] = []
    for entry in raw:
        name = str(entry["name"])
        doc = str(entry.get("description") or entry.get("title") or name).strip()
        out.append((name, doc, ":object"))
    return out


def compile_specir_onto() -> CompiledPackage:
    """Compile all 14 `specir.models.domain` classes + 12 canonical relations into Ring 1 `specir/onto`."""
    return compile_models_to_package(
        discover_specir_models(),
        pkg_id="specir/onto",
        context="specir.onto",
        version="0.1.0",
        iri="urn:kimun:pkg:specir:onto:",
        default_prefix="specir",
        extra_relations=load_specir_relation_types(),
    )


def render_views_manifest(views_entry_path: Path) -> str:
    """Build Ring 3 `specir/views` `pkg.edn` pinned to `views_entry_path`'s SHA-256."""
    sha = hashlib.sha256(views_entry_path.read_bytes()).hexdigest()
    return (
        '{:id specir/views, '
        ':ring 3, '
        ':version "0.1.0", '
        ':requires {specir/onto "0.1.0", vocab/rdf "1.0.0", vocab/rdfs "1.0.0"}, '
        ':provides {:views [specir/capabilities specir/trace-chain specir/piece-deps], '
        ':hooks [specir/action-invokes-api specir/interface-field-served specir/capability-has-test specir/no-graph-ui-pron-dep]}, '
        ':entry "src/specir/views.clj", '
        f':sha256 "{sha}"}}\n'
    )


def main() -> None:
    """Materialize `kimun/packages/specir/onto` and update `kimun/packages/specir/views/pkg.edn`."""
    onto_pkg = compile_specir_onto()
    onto_dir = REPO_ROOT / "kimun" / "packages" / "specir" / "onto"
    write_compiled_package(onto_pkg, onto_dir)

    views_dir = REPO_ROOT / "kimun" / "packages" / "specir" / "views"
    views_entry = views_dir / "src" / "specir" / "views.clj"
    if not views_entry.is_file():
        raise FileNotFoundError(f"Expected Ring 3 entry at {views_entry}")
    (views_dir / "pkg.edn").write_text(render_views_manifest(views_entry), encoding="utf-8")

    print(
        json.dumps(
            {
                "onto": {
                    "pkg_id": onto_pkg.pkg_id,
                    "models": len(onto_pkg.models),
                    "sha256": onto_pkg.sha256,
                    "lost": len(onto_pkg.lost),
                },
                "views": {
                    "pkg_id": "specir/views",
                    "sha256": hashlib.sha256(views_entry.read_bytes()).hexdigest(),
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
