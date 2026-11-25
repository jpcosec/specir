"""Style resolution, the error root and the notations of specIR, over sldb's notation mechanism.

The renderers color elements with the one precedence that sldb owns (glyph > `style.kinds` of the
spec > palette, `sldb.notations.resolve_style`) and write text in the ink of sldb's builtin
`default` palette. The notations themselves (the eight UML ones) are specIR's content now:
`data/notations/*.yml`, listed by `builtin_notations` and loaded by `load_notation` through sldb's
loader and validator; `specir.install` seeds them in a store. The commands report sldb's loading and
validation errors (`NotationError`, the root of `ParseError` and `ValidationError`); the catalog
reports the typed errors of the catalog path rule.
`sldb.api` does not export the mechanism's types yet (asked to sldb's desk), so this module is the
only one of specIR that reaches `sldb.notations` (tests/test_imports.py allows it here and nowhere
else). When sldb exports them from `sldb.api.notations`, only these imports change."""

from __future__ import annotations

from functools import lru_cache

from importlib import resources
from pathlib import Path

from sldb.notations import (
    SHAPES,
    AmbiguousPathError,
    EndpointKindError,
    StructureError,
    DiagramType,
    InvalidColorError,
    NotationError,
    NotationSpec,
    PaletteSpec,
    UnknownIconError,
    UnknownKindError,
    UnknownNotationError,
    UnknownReferenceError,
    UnknownShapeError,
    ValidationError,
    check_palette,
    contrast,
    load_palette,
    notation_palette,
    resolve_color,
    resolve_style,
)
from sldb.notations import load_notation as _load_notation


#: The notation of each diagram type, by default: specIR's content (`data/notations/*.yml`).
DEFAULT_NOTATIONS: dict[str, str] = {
    "class": "uml-class",
    "state": "statechart",
    "component": "component",
    "deployment": "deployment",
    "sequence": "uml-sequence",
    "activity": "activity",
    "component_view_matrix": "component-view-matrix",
    "reflection": "reflection",
}


def notations_dir() -> Path:
    """The directory of the notations specIR owns and `specir.install` seeds in a store."""
    return Path(str(resources.files("specir").joinpath("data", "notations")))


def builtin_notations() -> dict[str, Path]:
    """The notations specIR brings, by name."""
    return {p.stem: p for p in sorted(notations_dir().glob("*.yml"))}


def load_notation(name_or_path: str | Path) -> NotationSpec:
    """Load and validate a notation (specIR's by name, or a YAML path) with sldb's mechanism."""
    return _load_notation(builtin_notations().get(str(name_or_path), name_or_path))


@lru_cache(maxsize=1)
def default_ink() -> dict[str, str]:
    """The text color (`{light, dark}`) of sldb's builtin `default` palette."""
    return load_palette().ink.model_dump()


__all__ = [
    "DEFAULT_NOTATIONS", "SHAPES", "AmbiguousPathError", "DiagramType", "EndpointKindError", "StructureError", "InvalidColorError", "NotationError",
    "NotationSpec", "PaletteSpec", "UnknownIconError", "UnknownKindError", "UnknownNotationError",
    "UnknownReferenceError", "UnknownShapeError", "ValidationError", "builtin_notations", "check_palette",
    "contrast", "default_ink", "load_notation", "notations_dir", "load_palette", "notation_palette", "resolve_color", "resolve_style",
]
