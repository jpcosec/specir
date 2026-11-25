"""Modelos de spec del tipo `catalog`."""

from specir.visual.diagram_specs.catalog.diagram_store_ref import DiagramStoreRef
from specir.visual.diagram_specs.catalog.aliases import _PATH_RULE
from specir.visual.diagram_specs.catalog.diagram_store_item import DiagramStoreItem
from specir.visual.diagram_specs.catalog.diagram_store import DiagramStore
from specir.visual.diagram_specs.catalog.diagram_store_envelope import DiagramStoreEnvelope

__all__ = ["DiagramStoreRef", "_PATH_RULE", "DiagramStoreItem", "DiagramStore", "DiagramStoreEnvelope"]
