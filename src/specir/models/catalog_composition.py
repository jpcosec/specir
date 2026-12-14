"""The composition of specIR's catalog screen, as data: a document a store keeps (seeded by
`specir.install`, per sldb's `docs/architecture/packages.md`: a package declares a model of its
own and seeds a document of it).

It does not draw anything and names no component of its own: the panels are the views surface
already has — `diagram` (the graph editor, `Spec2VizInspectorView`) and `source` (the text
editor) in its workbench router — and the text editor is bound to the selected node, so surface
opens the document of the node chosen in the graph. The categories are the catalog's own
grouping (`specir.visual.catalog.sections.by_category` over `CatalogItem`s: category, then its
diagrams); `categories_from_items` applies that grouping without importing the HTML layer.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from pydantic import BaseModel, Field, model_validator
from sldb.api import StructuredNLDoc

#: The category of a catalog item that declares none, as in `specir.catalog.loader`.
DEFAULT_CATEGORY = "Otras Vistas"

#: The surface view that edits a graph; the text panel's view and what it binds to.
GRAPH_VIEW = "diagram"
TEXT_VIEW = "source"
SELECTED_NODE = "selected_node"


class CatalogDiagram(BaseModel):
    """One diagram of the catalog: the view (its id and title) and its diagram type, plus the
    catalog item's description, notes, tags, label, nav and src — the fields surface shows for
    the selected item. A `src`-only vista (image/mmd/puml, no spec) carries its vista id and
    its `src` (relative to the project root); surface renders it inline, read-only."""

    id: str = Field(description="The diagram's id in the catalog (the `SpecDoc` id of its spec, surface's `activeSpecId`; a `src`-only vista's own id).")
    title: str = Field(default="", description="The diagram's title, shown in the category list.")
    diagram_type: str = Field(default="", description="The diagram's type (a notation's `diagram_type`), when the catalog data carries it.")
    description: str = Field(default="", description="The catalog item's description (`desc`).")
    notes: list[str] = Field(default_factory=list, description="The catalog item's notes.")
    tags: list[str] = Field(default_factory=list, description="The catalog item's tags (`tags`), for filtering.")
    label: str = Field(default="", description="The catalog item's label (`lbl`).")
    nav: str = Field(default="", description="The catalog item's nav label (`nav`).")
    src: str = Field(default="", description="The catalog item's source path (`src`), relative to the project root; set on `src`-only vistas.")


class CatalogCategory(BaseModel):
    """A category of the catalog with its diagrams, in catalog order."""

    name: str = Field(description="The category's name (`CatalogItem.category`).")
    diagrams: list[CatalogDiagram] = Field(description="The diagrams of the category, in catalog order.")

    @model_validator(mode="after")
    def _non_empty(self) -> CatalogCategory:
        if not self.name.strip():
            raise ValueError("a catalog category has a name")
        if not self.diagrams:
            raise ValueError(f"catalog category {self.name!r} has no diagrams")
        ids = [diagram.id for diagram in self.diagrams]
        if any(not diagram_id.strip() for diagram_id in ids):
            raise ValueError(f"catalog category {self.name!r} has a diagram without id")
        if len(set(ids)) != len(ids):
            raise ValueError(f"catalog category {self.name!r} repeats a diagram id")
        return self


class CatalogPanel(BaseModel):
    """One panel of the catalog screen: a surface view, and what its content binds to."""

    view: str = Field(description="The surface view id that renders this panel (`diagram`, `source`).")
    binds_to: str = Field(default="", description="What the panel shows: `selected_diagram` for the graph, `selected_node` for the text of the selected node.")


class CatalogCompositionDoc(StructuredNLDoc):
    """The composition of the catalog screen: categories with their diagrams, the graph editor
    panel and the text editor panel bound to the selected node. Seeded once by `specir.install`
    as `specir/catalog-composition`; editable as any document of the store."""

    __authority__ = "authored"
    __semantics__ = {"type": ["specir", "catalog", "composition"], "layer": ["presentation"]}
    __template__ = """---
categories: ⸢rev•categories⸥
graph_editor: ⸢rev•graph_editor⸥
text_editor: ⸢rev•text_editor⸥
---

# ⸢rev•title⸥

## Description

⸢rev,markdown•description⸥
""".strip()

    title: str = Field(description="The catalog screen's title, shown as the H1 heading.")
    categories: list[CatalogCategory] = Field(description="The catalog's categories with their diagrams, in catalog order.")
    graph_editor: CatalogPanel = Field(description="The graph editor panel: surface's `diagram` view over the selected diagram.")
    text_editor: CatalogPanel = Field(description="The text editor panel: surface's `source` view over the document of the selected node.")
    description: str = Field(default="", description="Markdown section describing the catalog screen.")

    @model_validator(mode="after")
    def _panels(self) -> CatalogCompositionDoc:
        if not self.categories:
            raise ValueError("the catalog composition has no categories")
        names = [category.name for category in self.categories]
        if len(set(names)) != len(names):
            raise ValueError("the catalog composition repeats a category")
        if self.graph_editor.view != GRAPH_VIEW:
            raise ValueError(f"the graph editor panel is surface's {GRAPH_VIEW!r} view, not {self.graph_editor.view!r}")
        if self.text_editor.view != TEXT_VIEW:
            raise ValueError(f"the text editor panel is surface's {TEXT_VIEW!r} view, not {self.text_editor.view!r}")
        if self.text_editor.binds_to != SELECTED_NODE:
            raise ValueError(f"the text editor shows the document of the {SELECTED_NODE!r}, not {self.text_editor.binds_to!r}")
        return self


def _field(item: Any, name: str) -> Any:
    return item.get(name) if isinstance(item, dict) else getattr(item, name, None)


def _str_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value.strip() else []
    return [str(v) for v in value if str(v).strip()]


def _diagram_of(item: Any) -> CatalogDiagram:
    return CatalogDiagram(
        id=str(_field(item, "id") or ""),
        title=str(_field(item, "title") or ""),
        diagram_type=str(_field(item, "diagram_type") or ""),
        description=str(_field(item, "description") or _field(item, "desc") or ""),
        notes=_str_list(_field(item, "notes")),
        tags=_str_list(_field(item, "tags")),
        label=str(_field(item, "label") or _field(item, "lbl") or ""),
        nav=str(_field(item, "nav") or ""),
        src=str(_field(item, "src") or ""),
    )


def categories_from_items(items: Iterable[Any]) -> list[CatalogCategory]:
    """The catalog's categories from its items (`CatalogItem`s, or mappings with the same fields):
    grouped by category in first-seen order, each category with its diagrams — the grouping
    `specir.visual.catalog.sections.by_category` draws, as composition data."""
    grouped: dict[str, list[CatalogDiagram]] = {}
    for item in items:
        category = _field(item, "category") or DEFAULT_CATEGORY
        grouped.setdefault(category, []).append(_diagram_of(item))
    return [CatalogCategory(name=name, diagrams=diagrams) for name, diagrams in grouped.items()]
