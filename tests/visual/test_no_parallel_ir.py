"""e8-113: no hay representacion paralela de specIR. `visual/ir.py`, `visual/compilers/` y
`visual/spec_models.py` no existen, ningun modulo de `src/specir` los importa, y los exportes
leen la vista resuelta de sldb con la misma salida que antes (el `json` incluido)."""

from __future__ import annotations

import ast
import json
from pathlib import Path

from specir.visual.render_file import render_to_file

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures" / "spec2viz" / "tests" / "fixtures"
EXAMPLES = HERE / "fixtures" / "spec2viz" / "examples"

DROPPED = ("src/specir/visual/ir.py", "src/specir/visual/spec_models.py", "src/specir/visual/compilers")


def test_the_parallel_representation_files_are_gone() -> None:
    for relative in DROPPED:
        assert not (REPO / relative).exists(), relative


def test_nothing_in_specir_imports_them() -> None:
    offenders = {}
    for path in sorted((REPO / "src" / "specir").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and node.module:
                module = node.module
            elif isinstance(node, ast.Import):
                module = None
                names = [alias.name for alias in node.names]
                hits = [n for n in names if n.startswith(("specir.visual.ir", "specir.visual.compilers", "specir.visual.spec_models"))]
                if hits:
                    offenders.setdefault(str(path.relative_to(REPO)), []).extend(hits)
                continue
            else:
                continue
            if module.startswith(("specir.visual.ir", "specir.visual.compilers", "specir.visual.spec_models")):
                offenders.setdefault(str(path.relative_to(REPO)), []).append(module)
    assert not offenders, offenders


def test_the_public_api_has_no_compile_ir_or_ir_dataclasses() -> None:
    import specir.visual as visual

    assert "compile_ir" not in visual.__all__
    assert not [name for name in visual.__all__ if name.endswith("IR") and name != "EnforcementArtifact"]


def test_the_json_output_is_the_same_as_before(tmp_path) -> None:
    out = render_to_file(FIXTURES / "state.quotation.yml", out=tmp_path, renderer="json")
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["entity"] == "Quotation"
    assert payload["initial"] == "browsing"
    assert payload["states"][0] == {"id": "browsing", "label": "Browsing", "contains": None, "initial": True}


def test_the_reflection_json_keeps_its_fingerprint(tmp_path) -> None:
    out = render_to_file(EXAMPLES / "reflection" / "canonical.yml", out=tmp_path)
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["fingerprint"] == "1c8a387f61b55a8337dc871c73141d63f49d12f16946f462531f3e02c1615b2a"
    assert payload["facts"][0] == {"source": "api", "target": "core", "relation": "uses", "context": {}}


def test_a_text_export_reads_the_resolved_view(tmp_path) -> None:
    out = render_to_file(FIXTURES / "component.quotation.yml", out=tmp_path)
    text = out.read_text(encoding="utf-8")
    assert "flowchart TD" in text and "QuotationFlow" in text
