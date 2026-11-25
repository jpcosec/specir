"""The diagram spec classes are specIR's: the fixture specs validate against them."""

from __future__ import annotations

from pathlib import Path

import pytest

from specir.visual.notation_style import NotationError
from specir.visual.spec_models import SPEC_MODELS, load_spec, validate_spec

FIXTURES = Path(__file__).parent / "fixtures"
#: Catalog files (not diagram specs) among the fixtures' YAML.
NOT_SPECS = {"vistas.yml", "architecture-vistas.yml", "project.yml"}


def valid_specs() -> list[Path]:
    """The fixture specs: all but the invalid ones, the catalog files and the copy of spec2viz's docs
    that `fixtures/catalog/docs` repeats."""
    return [p for p in sorted(FIXTURES.rglob("*.yml")) if "invalid" not in p.parts and p.name not in NOT_SPECS and (FIXTURES / "catalog" / "docs") not in p.parents]


def test_there_are_38_distinct_specs() -> None:
    assert len(valid_specs()) == 38


@pytest.mark.parametrize("path", valid_specs(), ids=lambda p: str(p.relative_to(FIXTURES)))
def test_spec_validates_against_specirs_classes(path: Path) -> None:
    model = load_spec(path)
    assert type(model) in SPEC_MODELS
    validate_spec(model)


@pytest.mark.parametrize("path", sorted((FIXTURES / "spec2viz" / "tests" / "fixtures" / "invalid").glob("*.yml")), ids=lambda p: p.name)
def test_invalid_specs_fail_with_a_notation_error(path: Path) -> None:
    with pytest.raises(NotationError):
        validate_spec(load_spec(path))
