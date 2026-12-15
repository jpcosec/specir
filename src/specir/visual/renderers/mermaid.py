"""Renderer mermaid: despacha la vista resuelta de sldb (`resolve_view`, un `dict`) a
`view_mermaid` (con la sintaxis propia de clase/actividad). Sin representación intermedia
propia: lo que no es un `dict` es `RenderError`."""
from __future__ import annotations

from specir.visual.exceptions import RenderError

# flowcharts con el layout ELK y aristas ortogonales (curva linear sobre los codos que calcula ELK):
# con nodos anidados o un nodo central, dagre cruza y curva las flechas largas y pisa los rotulos
FLOWCHART_CONFIG = "---\nconfig:\n  layout: elk\n  flowchart:\n    curve: linear\n---"

#: The id of the pseudostate that the transitions without a source state leave. En la vista
#: resuelta de un SpecDoc no hay transicion sin origen; el id queda para los exportes de estado.
ANY_STATE_ID = "__any_state"

#: El `from_` de una transicion cuyo estado de origen no se nombra (proyeccion del grafo).
ANY_STATE = "*"


class MermaidRenderer:
    def render(self, ir) -> str:
        if not isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            raise RenderError(f"MermaidRenderer cannot render {type(ir).__name__}")
        from specir.visual.renderers.view_mermaid import (
            view_to_mermaid, view_to_mermaid_activity, view_to_mermaid_class,
        )

        # el exporte de texto despacha clase/actividad a su sintaxis propia; el
        # flowchart generico de `view_to_mermaid` queda para el catalogo
        handlers = {
            "class": view_to_mermaid_class,
            "activity": view_to_mermaid_activity,
        }
        return handlers.get(ir.get("diagram_type"), view_to_mermaid)(ir)


__all__ = ["ANY_STATE", "ANY_STATE_ID", "FLOWCHART_CONFIG", "MermaidRenderer"]
