"""Style resolution and the error root of sldb's notations, taken from SLDB, never defined here.

The renderers color elements with the one precedence that sldb owns (glyph > `style.kinds` of the
spec > palette, `sldb.notations.resolve_style`) and write text in the ink of sldb's builtin
`default` palette (`sldb.notations.load_palette`). The commands report sldb's loading and
validation errors (`sldb.notations.NotationError`, the root of `ParseError` and `ValidationError`).
The catalog (IR13b) reports the typed errors of the catalog path rule (`AmbiguousPathError`,
`UnknownReferenceError`, `UnknownNotationError`) and picks a view's notation with
`DEFAULT_NOTATIONS` and `builtin_notations`.
The notation and palette tests ported from spec2viz (IR13e, tests/visual/test_notations_parity.py)
load, validate and compare sldb's notations and palettes with the rest of what this module
re-exports from `sldb.notations`: `load_notation`, `NotationSpec`, `SHAPES`, `DiagramType`,
`load_palette`, `PaletteSpec`, `check_palette`, `contrast`, `resolve_color` and the typed errors
(`ValidationError`, `InvalidColorError`, `UnknownIconError`, `UnknownKindError`,
`UnknownShapeError`). Nothing here is defined by specIR.
`sldb.api` does not export these yet (asked to sldb's desk), so this module is the only one of
specIR that reaches `sldb.notations` (tests/test_imports.py allows it here and nowhere else). When
sldb exports them from `sldb.api.notations`, only these imports change.

`sldb.api.notations` already re-exports `resolve_style`, `load_palette`, `NotationError`,
`AmbiguousPathError`, `UnknownNotationError`, `UnknownReferenceError`, `DEFAULT_NOTATIONS`,
`builtin_notations` and `DiagramType`, so those are taken from there. The names still taken from
`sldb.notations` below (`SHAPES`, `InvalidColorError`, `NotationSpec`, `PaletteSpec`,
`UnknownIconError`, `UnknownKindError`, `UnknownShapeError`, `ValidationError`, `check_palette`,
`contrast`, `load_notation`, `notation_palette`, `resolve_color`) are not re-exported by
`sldb.api.notations` yet (to be asked to sldb's desk); this module is the only one allowed to
reach them, and only for those names."""

from __future__ import annotations

from functools import lru_cache

from sldb.api.notations import (
    DEFAULT_NOTATIONS,
    AmbiguousPathError,
    DiagramType,
    NotationError,
    UnknownNotationError,
    UnknownReferenceError,
    builtin_notations,
    load_palette,
    resolve_style,
)
from sldb.notations import (
    SHAPES,
    InvalidColorError,
    NotationSpec,
    PaletteSpec,
    UnknownIconError,
    UnknownKindError,
    UnknownShapeError,
    ValidationError,
    check_palette,
    contrast,
    load_notation,
    notation_palette,
    resolve_color,
)


@lru_cache(maxsize=1)
def default_ink() -> dict[str, str]:
    """The text color (`{light, dark}`) of sldb's builtin `default` palette."""
    return load_palette().ink.model_dump()


__all__ = [
    "DEFAULT_NOTATIONS", "SHAPES", "AmbiguousPathError", "DiagramType", "InvalidColorError", "NotationError",
    "NotationSpec", "PaletteSpec", "UnknownIconError", "UnknownKindError", "UnknownNotationError",
    "UnknownReferenceError", "UnknownShapeError", "ValidationError", "builtin_notations", "check_palette",
    "contrast", "default_ink", "load_notation", "load_palette", "notation_palette", "resolve_color", "resolve_style",
]
