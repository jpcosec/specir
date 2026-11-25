"""Carga de un spec de diagrama a su modelo por tipo."""

from specir.visual.diagram_specs.loader.any_diagram import ADAPTER, VALID_TYPES, AnyDiagram
from specir.visual.diagram_specs.loader.load import load
from specir.visual.diagram_specs.loader.unknown_keys import unknown_keys

__all__ = ["load", "unknown_keys", "AnyDiagram", "ADAPTER", "VALID_TYPES"]
