"""Render dispatch: the six text renderers plus `reader-html` (the self-contained reader-mode
HTML of graph_ui, drawn from the resolved view, not an IR), by name, with their extensions and the
default renderer per diagram type of the resolved view (`diagram_type`). HTML of a diagram comes only
from graph_ui's reader."""
from __future__ import annotations

from sldb.api.notations import EnforcementArtifact

from specir.visual.exceptions import RenderError
from specir.visual.renderers.bpmn import BpmnRenderer
from specir.visual.renderers.d2 import D2Renderer
from specir.visual.renderers.json_out import JsonRenderer
from specir.visual.renderers.mermaid import MermaidRenderer
from specir.visual.renderers.plantuml import PlantUMLRenderer
from specir.visual.renderers.python_statemachine import PythonStatemachineRenderer
from specir.visual.renderers.reader_html import ReaderHtmlRenderer
from specir.visual.renderers.scxml import ScxmlRenderer
from specir.visual.renderers.vega import VegaRenderer


RENDERER_MAP = {
    "plantuml": PlantUMLRenderer,
    "vega":     VegaRenderer,
    "mermaid":  MermaidRenderer,
    "d2":       D2Renderer,
    "bpmn":     BpmnRenderer,
    "reader-html": ReaderHtmlRenderer,
    "json":     JsonRenderer,
    "scxml":    ScxmlRenderer,
    "python-statemachine": PythonStatemachineRenderer,
}

EXT_MAP = {
    "plantuml": ".puml",
    "vega":     ".vega.json",
    "mermaid":  ".mmd",
    "d2":       ".d2",
    "bpmn":     ".bpmn",
    "reader-html": ".reader.html",
    "json":     ".artifact.json",
    "scxml":    ".scxml",
    "python-statemachine": ".py",
}

#: Renderer por defecto de cada `diagram_type` de la vista resuelta (antes: por tipo de IR).
DEFAULT_RENDERER = {
    "class":      "mermaid",
    "sequence":   "plantuml",
    "state":      "plantuml",
    "component":  "mermaid",
    "activity":   "plantuml",
    "deployment": "plantuml",
    "component_view_matrix": "vega",
    "reflection": "json",
}


def render(source, renderer: str | None = None) -> str | dict:
    """Renderiza la vista resuelta (`dict` de `resolve_view`) o un `EnforcementArtifact`.

    Sin `renderer`, el default es el de su `diagram_type` (`EnforcementArtifact`: `json`)."""
    if isinstance(source, EnforcementArtifact):
        name = renderer or "json"
    elif isinstance(source, dict):
        diagram_type = source.get("diagram_type") or ""
        name = renderer or DEFAULT_RENDERER.get(diagram_type)
        if name is None:
            raise RenderError(f"No default renderer for diagram_type {diagram_type!r}")
    else:
        raise RenderError(f"No default renderer for {type(source).__name__}")
    cls = RENDERER_MAP.get(name)
    if cls is None:
        raise RenderError(f"Unknown renderer: {name}")
    return cls().render(source)


__all__ = ["DEFAULT_RENDERER", "EXT_MAP", "RENDERER_MAP", "JsonRenderer", "render"]
