"""Renderer PlantUML: despacha la vista resuelta de sldb (`resolve_view`, un `dict`) a
`view_plantuml`. Sin representación intermedia propia: lo que no es un `dict` es
`RenderError`."""
from __future__ import annotations

from specir.visual.exceptions import RenderError


class PlantUMLRenderer:
    def render(self, ir) -> str:
        if not isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            raise RenderError(f"PlantUMLRenderer cannot render {type(ir).__name__}")
        from specir.visual.renderers.view_plantuml import view_to_plantuml

        return view_to_plantuml(ir)


__all__ = ["PlantUMLRenderer"]
