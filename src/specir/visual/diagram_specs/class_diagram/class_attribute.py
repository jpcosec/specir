"""`class_attribute`."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from specir.visual.diagram_specs.class_diagram.aliases import MemberName
from specir.visual.diagram_specs.class_diagram.aliases import TypeName
from specir.visual.diagram_specs.class_diagram.aliases import Visibility


class ClassAttribute(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: MemberName
    type: TypeName
    visibility: Visibility = "public"
    static: bool = False
