"""Style resolution and the error root of sldb's notations, taken from SLDB, never defined here.

The renderers color elements with the one precedence that sldb owns (glyph > `style.kinds` of the
spec > palette, `resolve_style`) and write text in the ink of sldb's builtin `default` palette
(`load_palette`). The commands report sldb's loading and validation errors (`NotationError`, the
root of `ParseError` and `NotationValidationError`). The catalog (IR13b) reports the typed errors of the
catalog path rule (`AmbiguousPathError`, `UnknownReferenceError`, `UnknownNotationError`). A view's
notation is picked from specIR's own notations (`specir.own_notations`), never from sldb's.
The notation and palette tests ported from spec2viz (IR13e, tests/visual/test_notations_parity.py)
load, validate and compare sldb's notations and palettes with the rest of what this module
re-exports: `load_notation`, `NotationSpec`, `NOTATION_SHAPES`, `DiagramType`, `load_palette`,
`PaletteSpec`, `check_palette`, `wcag_contrast`, `resolve_color`, `notation_palette` and the typed
errors (`NotationValidationError`, `InvalidColorError`, `UnknownIconError`, `UnknownKindError`,
`UnknownShapeError`). Nothing here is defined by specIR, and everything comes from the public
`sldb.api` (sldb 3bad011f5 exports them at the root, three renamed)."""

from __future__ import annotations

from functools import lru_cache

from sldb.api import (
    AmbiguousPathError,
    DiagramType,
    NotationError,
    UnknownNotationError,
    UnknownReferenceError,
    load_palette,
    resolve_style,
    NOTATION_SHAPES,
    InvalidColorError,
    NotationSpec,
    PaletteSpec,
    UnknownIconError,
    UnknownKindError,
    UnknownShapeError,
    NotationValidationError,
    check_palette,
    wcag_contrast,
    load_notation,
    notation_palette,
    resolve_color,
)


@lru_cache(maxsize=1)
def default_ink() -> dict[str, str]:
    """The text color (`{light, dark}`) of sldb's builtin `default` palette."""
    return load_palette().ink.model_dump()


__all__ = [
    "NOTATION_SHAPES", "AmbiguousPathError", "DiagramType", "InvalidColorError", "NotationError",
    "NotationSpec", "PaletteSpec", "UnknownIconError", "UnknownKindError", "UnknownNotationError",
    "UnknownReferenceError", "UnknownShapeError", "NotationValidationError", "check_palette",
    "wcag_contrast", "default_ink", "load_notation", "load_palette", "notation_palette", "resolve_color", "resolve_style",
]
