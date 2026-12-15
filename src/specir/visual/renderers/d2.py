"""Renderer D2: despacha la vista resuelta de sldb (`resolve_view`, un `dict`) a
`view_d2`. Sin representación intermedia propia: lo que no es un `dict` es `RenderError`."""
from __future__ import annotations

from specir.visual.exceptions import RenderError


class D2Renderer:
    def render(self, ir) -> str:
        if not isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            raise RenderError(f"D2Renderer cannot render {type(ir).__name__}")
        from specir.visual.renderers.view_d2 import view_to_d2

        return view_to_d2(ir)


__all__ = ["D2Renderer"]
