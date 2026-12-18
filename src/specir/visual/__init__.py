"""specIR's visual layer: the projections of the graph to a component spec (IR11); its
renderers, mermaid linter, JSON Schema export, packaged resources and the render, lint and
schema commands are in `specir.visual.renderers`, `lint_mermaid`, `schema`, `templates/`,
`render_file` and `commands` (IR12); the catalog as data (its composition in a store and as a
static site) is in `specir.catalog`. IR13d extends this module with the public API of the layer.

Los exportes leen la vista resuelta de sldb (`sldb.api.resolve_view`); no hay
representacion intermedia propia ni compiladores: `render_file` resuelve la vista en un store
temporal y los renderers despachan por `diagram_type` (el `json` sale del spec cargado, porque
la vista no trae todos sus campos).

The spec models of the eight diagram types are sldb's (D3) and are only re-exported here for the
visual layer's callers; nothing of them is defined in specIR. `load_spec` and `validate_spec` are
used from `sldb.api` directly, without a wrapper. So are syncing a spec to the store
(`SpecSync`, `sync_spec`; `sldb notations sync --spec`, D1) and generating a component spec from a
graph, a snapshot or the Python AST (`component_spec_from_graph`, `component_spec_from_python`,
`write_component_spec`; `sldb notations from-graph`, D2): specIR defines none of them (IR13a). So are
the matching of atoms with diagram elements and the coverage per view (`sldb.api`, D4) and
the catalog's path rule, validation and sync (`sldb.api`, `sldb notations sync --catalog`,
D1).

The public API of the layer (IR13d) covers what the `spec2viz` package exported: `render` (with
`RENDERER_MAP`, `EXT_MAP` and `DEFAULT_RENDERER`), `render_to_file` and its provenance header
(`with_provenance`, `provenance_header`, `provenance_text`), `json_schema` and `write_json_schema`,
plus the mermaid linter (`lint_mermaid`, `assert_mermaid_ok`). spec2viz's `load` and `validate` are
sldb's `load_spec` and `validate_spec` (`sldb.api`), used directly and not re-exported
here. The `specir` command is `specir.cli`."""

from sldb.api import (
    ActivityDiagram,
    BaseDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    EnforcementArtifact,
    EnforcementFact,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    StateDiagram,
)
from specir.visual.activity_from_edges import activity_from_edges
from specir.visual.exceptions import CompileError, RenderError, Spec2VizError
from specir.visual.lint_mermaid import MermaidEngineUnavailable, MermaidLintError, assert_mermaid_ok, lint_mermaid
from specir.visual.normalize import differences, equivalent, normalize
from specir.visual.projections import component_spec_of, view_graph
from specir.visual.render_file import provenance_header, provenance_text, render_to_file, with_provenance
from specir.visual.renderers import DEFAULT_RENDERER, EXT_MAP, RENDERER_MAP, render
from specir.visual.schema import json_schema, write_json_schema

#: The eight diagram spec models of sldb.
SPEC_MODELS = (
    ClassDiagram, SequenceDiagram, StateDiagram, ComponentDiagram,
    ActivityDiagram, DeploymentDiagram, MatrixDiagram, ReflectionDiagram,
)

__all__ = [
    "CompileError", "RenderError", "Spec2VizError",
    "differences", "equivalent", "normalize",
    "component_spec_of", "view_graph",
    "SPEC_MODELS", "ActivityDiagram", "BaseDiagram", "ClassDiagram", "ComponentDiagram", "DeploymentDiagram",
    "EnforcementArtifact", "EnforcementFact", "MatrixDiagram", "ReflectionDiagram", "SequenceDiagram",
    "StateDiagram",
    # IR13d: the rest of what the spec2viz package exported, and the linter.
    "DEFAULT_RENDERER", "EXT_MAP", "RENDERER_MAP", "render",
    "activity_from_edges", "provenance_header", "provenance_text", "render_to_file", "with_provenance",
    "json_schema", "write_json_schema",
    "MermaidEngineUnavailable", "MermaidLintError", "assert_mermaid_ok", "lint_mermaid",
]
