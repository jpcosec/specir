"""Base común de los modelos de spec por tipo de diagrama."""

from specir.visual.diagram_specs.base.base_diagram import BaseDiagram
from specir.visual.diagram_specs.base.doc_ref import DOC_REF_PATTERN, DocRef
from specir.visual.diagram_specs.base.extensions import EXTENSION_PREFIX, move_extensions
from specir.visual.diagram_specs.base.metadata import Metadata
from specir.visual.diagram_specs.base.style import Style
from specir.visual.notation_style import DiagramType

__all__ = ["BaseDiagram", "DOC_REF_PATTERN", "DocRef", "EXTENSION_PREFIX", "move_extensions", "Metadata", "Style", "DiagramType"]
