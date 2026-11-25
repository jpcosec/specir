"""Errors of specIR's visual layer, migrated from `spec2viz.exceptions` with their names.

`ValidationError` and its typed subclasses are sldb's mechanism (re-exported by
`specir.visual.notation_style`). `ParseError` is the one error of the spec classes that specIR owns
now: a spec that cannot be read or does not meet the schema of its type; it is a `NotationError`, as
before. IR11 brought the root and `CompileError`; IR12 adds `RenderError`."""

from specir.visual.notation_style import NotationError


class ParseError(NotationError):
    """A spec that cannot be read or does not meet the schema of its diagram type."""


class Spec2VizError(Exception):
    """Root of the errors of the visual layer (compilation and rendering)."""


class CompileError(Spec2VizError):
    """A spec that no compiler of specIR turns into an intermediate representation."""


class RenderError(Spec2VizError):
    """An intermediate representation that a renderer cannot draw, or rendered text that breaks
    its engine (`specir.visual.lint_mermaid.MermaidLintError`)."""


__all__ = ["ParseError", "Spec2VizError", "CompileError", "RenderError"]
