"""The notations specIR owns, by name, from the single listing of `specir/data/notations/*.yml`.

`sldb` no longer brings builtin notations, so specIR resolves its own by name here and passes their
YAML paths to sldb's loader and sync. `specir.install` re-exports this listing (`notation_paths`) and
seeds exactly these files; nothing else enumerates the directory.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path


def notations_dir() -> Path:
    """The directory of the notations specIR distributes (`specir/data/notations/`)."""
    return Path(str(resources.files("specir").joinpath("data", "notations")))


def notation_paths() -> list[Path]:
    """Every notation specIR owns (the eight UML ones, `specir-layers`, `bpmn`, `ifml`, `orca` and `rings`), in file order."""
    return sorted(notations_dir().glob("*.yml"))


def own_notations() -> dict[str, Path]:
    """The notations specIR owns by name (the stem of each file in `notation_paths()`, the single listing)."""
    return {path.stem: path for path in notation_paths()}


def own_notation_path(name: str) -> Path | None:
    """The YAML path of specIR's own notation `name`, or None when specIR does not own a notation by that name."""
    return own_notations().get(name)


#: specIR's default notation (by name) per diagram type: the mapping sldb carried for defaults
#: before it retired its builtin notations, copied here as specIR data.
DEFAULT_NOTATIONS_BY_TYPE: dict[str, str] = {
    "class": "uml-class",
    "state": "statechart",
    "component": "component",
    "deployment": "deployment",
    "sequence": "uml-sequence",
    "activity": "activity",
    "component_view_matrix": "component-view-matrix",
    "reflection": "reflection",
    "rings": "rings",
}


def default_notation_path(diagram_type: str) -> Path | None:
    """The YAML path of specIR's default notation for `diagram_type`, or None when the type has none."""
    name = DEFAULT_NOTATIONS_BY_TYPE.get(diagram_type)
    return own_notation_path(name) if name is not None else None


def default_notation_for_spec(spec_path: Path) -> Path | None:
    """The YAML path of specIR's default notation for the spec at `spec_path` (by its `type`).

    sldb's `SpecSync.sync` no longer falls back to a builtin notation, so every scratch sync of a
    spec passes this one explicitly."""
    import yaml

    spec = yaml.safe_load(Path(spec_path).read_text(encoding="utf-8")) or {}
    return default_notation_path(str(spec.get("type") or ""))
