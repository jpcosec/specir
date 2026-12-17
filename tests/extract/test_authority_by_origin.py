"""The authority SLDB stamps on what an extractor writes follows its origin (IR05 D1-B):
`derivado` is `theorem` (a static rule over the code), `observado` is `generated` (read as is), and
`declarado` keeps the model's own, `authored`. The spec never repeats the code, so what is
derived from it must never pass for something a person wrote."""

from __future__ import annotations

from pathlib import Path

from extraction import documents, extracted, new_project

from specir.extract import extract, extract_routes


def authority(doc) -> str:
    return doc.provenance["authority"]


def origin(doc) -> str | None:
    return doc.payload.get("origen") or (doc.payload.get("attributes") or {}).get("origen")


def test_extracted_nodes_and_relations_are_machine_made(tmp_path: Path) -> None:
    """What is read or derived from the code never passes for something a person wrote. Observed
    is `generated`; derived is `theorem`, or `generated` while SLDB stamps one authority per
    transaction and the extraction mixes both origins."""
    project = new_project(tmp_path)
    extract(project)
    found = extracted(project)
    assert {origin(d) for d in found.values()} == {"derivado", "observado"}
    wrong = {key: (origin(d), authority(d)) for key, d in found.items()
             if authority(d) not in ({"generated"} if origin(d) == "observado" else {"theorem", "generated"})}
    assert wrong == {}


def test_declared_routes_stay_authored(tmp_path: Path) -> None:
    project = new_project(tmp_path)
    routes = project / "routes.yaml"
    routes.write_text("routes:\n  - {method: GET, route: /api/items}\n", encoding="utf-8")
    extract_routes(routes, project / ".sldb")
    declared = [d for d in documents(project).values() if d.model_name == "ApiOperationDoc"]
    assert [authority(d) for d in declared] == ["authored"]
