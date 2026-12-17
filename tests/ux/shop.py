"""The generic shop of tests/fixtures/shop_ui: a new store with specIR installed and its spec applied."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import sldb.api as api
import yaml

from specir.install import install, package_pythonpath

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "shop_ui"


def operations() -> list[dict]:
    spec = yaml.safe_load((FIXTURE / "spec.yaml").read_text(encoding="utf-8"))
    ops = [
        {"action": "create", "model": model, "id": name, "path": f"ui/{name}.md",
         "payload": {"origen": "declarado", "description": "", **payload}}
        for model, name, payload in spec["documents"]
    ]
    for number, (relation, source, target) in enumerate(spec["edges"]):
        name = f"edge-{number:02d}-{relation.replace('_', '-')}"
        ops.append({"action": "create", "model": "RelationDoc", "id": name, "path": f"ui/{name}.md",
                    "payload": {"title": name, "source_id": source, "target_id": target, "relation_type": relation,
                                "attributes": {"origen": "declarado", "verificacion": "sin_verificar"}, "description": name, "notes": ""}})
    return ops


def build(base: Path) -> Path:
    """`<base>/shop` with the schemas, the store and the spec. Returns the project root."""
    root = base / "shop"
    root.mkdir()
    shutil.copy(FIXTURE / "schemas.json", root / "schemas.json")
    api.init_store(root)
    install(root / ".sldb")
    api.apply_batch(root / ".sldb", operations(), pythonpath=package_pythonpath())
    return root


@pytest.fixture(scope="module")
def shop(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build(tmp_path_factory.mktemp("ui"))
