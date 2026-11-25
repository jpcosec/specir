"""`artifact_model`."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from specir.visual.diagram_specs.base.doc_ref import DocRef


class ArtifactModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str | None = Field(
        default=None, description="Optional display name for the deployed artifact."
    )
    kind: str = Field(
        default="component", description="Semantic artifact kind used in rendering."
    )
    atoms: list[str] = Field(
        default_factory=list,
        description="Optional atom ids (desk/atoms) that explain this element; the catalog shows exactly these instead of fuzzy matching.",
    )
    refs: list[DocRef] = Field(
        default_factory=list,
        description="Optional sldb document refs `Model:name` (or `store:Model:name` for a linked store) this element points at; the catalog resolves and lists them.",
    )
