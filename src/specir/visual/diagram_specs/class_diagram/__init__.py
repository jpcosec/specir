"""Modelos de spec del tipo `class_diagram`."""

from specir.visual.diagram_specs.class_diagram.aliases import Identifier
from specir.visual.diagram_specs.class_diagram.aliases import MemberName
from specir.visual.diagram_specs.class_diagram.aliases import TypeName
from specir.visual.diagram_specs.class_diagram.aliases import Label
from specir.visual.diagram_specs.class_diagram.aliases import Visibility
from specir.visual.diagram_specs.class_diagram.aliases import Multiplicity
from specir.visual.diagram_specs.class_diagram.class_parameter import ClassParameter
from specir.visual.diagram_specs.class_diagram.class_attribute import ClassAttribute
from specir.visual.diagram_specs.class_diagram.class_method import ClassMethod
from specir.visual.diagram_specs.class_diagram.class_definition import ClassDefinition
from specir.visual.diagram_specs.class_diagram.class_relation import ClassRelation
from specir.visual.diagram_specs.class_diagram.class_package import ClassPackage
from specir.visual.diagram_specs.class_diagram.class_data import ClassData
from specir.visual.diagram_specs.class_diagram.class_diagram import ClassDiagram

__all__ = ["Identifier", "MemberName", "TypeName", "Label", "Visibility", "Multiplicity", "ClassParameter", "ClassAttribute", "ClassMethod", "ClassDefinition", "ClassRelation", "ClassPackage", "ClassData", "ClassDiagram"]
