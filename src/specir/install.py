"""Install specIR's domain types in an SLDB store: a thin adapter over SLDB's own mechanisms.

- The model classes (`specir.models.domain`) are registered by SLDB's model registry,
  `sldb.api.add_model`, as deskops registers its own (`deskops.bootstrap`); a model the store
  already has is left as it is.
- SLDB's relation models (`init_relations`), `RuleDoc` and `ViewDoc` are registered when the
  store lacks them, as deskops does for `RuleDoc` (`deskops.lifecycle.ensure_rule_model`).
- The relation types, rules and views specIR distributes (`specir/data/*.yaml`) are SLDB document
  seeds, written and tracked by `sldb.api.scaffold_store` in `managed` mode, the mechanism
  deskops uses for its lifecycle graph: a store's copy that differs is restored and reported.
- The notations specIR distributes (`specir/data/notations/*.yml`: its layers notation,
  one glyph per domain type, the eight UML notations it owns `ifml` and the BPMN notation over
  activity specs) are loaded and validated by
  SLDB's own loader and seeded the same way: one `NotationDoc`, its `GlyphDoc` and `LinkDoc`
  documents and the `RelationTypeDoc` of its relations, with the payloads SLDB's
  `sync_notation` writes (`sldb.api.notations`), in the same single scaffold transaction.
  The diagram spec classes stay in SLDB (see `specir.visual.spec_models`): SLDB's own
  `load_spec`/`validate_spec` union is bound to them, so specIR only re-exports them.

Nothing here validates, renders or tracks a document: SLDB does. Running it twice changes
nothing the second time.

    python -m specir.install --store PATH/.sldb
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

import sldb.api as api
import yaml

from sldb.api.notations.glyph_payload import glyph_payload
from sldb.api.notations.link_payload import link_payload
from sldb.api.notations.notation_payloads import notation_payload, palette_payload, relation_type_payload
from sldb.api.notations.sync_constants import MODEL_REFS, NOTATIONS_DIR, PALETTES_DIR
from sldb.api.notations.sync_constants import RELATION_TYPES_DIR as NOTATION_RELATION_TYPES_DIR

from specir.models.domain import DOMAIN_MODELS
from specir.visual.notation_style import load_notation, notation_palette

#: Where the seeds land in the store's project, relative to its root.
RELATION_TYPES_DIR = "specir/relation-types"
RULES_DIR = "specir/rules"
VIEWS_DIR = "specir/views"

#: SLDB's own models specIR's data needs, by name and model ref.
SLDB_MODELS = {
    "RuleDoc": "sldb.models.rule_doc:RuleDoc",
    "ViewDoc": "sldb.models.notation_models:ViewDoc",
    # The owned notations (`specir-layers`, `ifml`, `bpmn` and the eight UML ones) are seeded as NotationDoc/GlyphDoc/LinkDoc documents.
    **{name: MODEL_REFS[name] for name in ("NotationDoc", "GlyphDoc", "LinkDoc", "PaletteDoc")},
    # The acceptance test of a capability is one of deskops's materializations (`accepted_by`).
    "MaterializationContractDoc": "deskops.models:MaterializationContractDoc",
}


def package_pythonpath() -> str:
    """The directory `specir` is imported from: what SLDB needs to import the model classes."""
    return str(Path(__file__).resolve().parents[1])


def model_ref(model: type) -> str:
    return f"{model.__module__}:{model.__name__}"


def _data(name: str) -> list[dict[str, Any]]:
    return yaml.safe_load(resources.files("specir").joinpath("data", name).read_text(encoding="utf-8"))


def relation_type_seeds() -> list[api.Seed]:
    """One managed document seed per relation type of `relation_types.yaml`."""
    seeds = []
    for spec in _data("relation_types.yaml"):
        payload = {"direction": "directed", "condition": "", **spec}
        name = f"type-{spec['name']}"
        seeds.append(api.Seed(path=f"{RELATION_TYPES_DIR}/{name}.md", mode="managed", document={"model": "RelationTypeDoc", "name": name, "payload": payload}, track=True))
    return seeds


def rule_seeds() -> list[api.Seed]:
    """One managed document seed per rule of `rules.yaml`."""
    seeds = []
    for spec in _data("rules.yaml"):
        name = spec["name"]
        payload = {"where": "", "message": "", **{k: v for k, v in spec.items() if k != "name"}}
        seeds.append(api.Seed(path=f"{RULES_DIR}/{name}.md", mode="managed", document={"model": "RuleDoc", "name": name, "payload": payload}, track=True))
    return seeds


def view_seeds() -> list[api.Seed]:
    """One managed document seed per view of `views.yaml` (the view's name is also its payload's `name`)."""
    return [api.Seed(path=f"{VIEWS_DIR}/{spec['name']}.md", mode="managed", document={"model": "ViewDoc", "name": spec["name"], "payload": spec}, track=True) for spec in _data("views.yaml")]


def notations_dir() -> Path:
    """The directory of the notations specIR distributes (`specir/data/notations/`)."""
    return Path(str(resources.files("specir").joinpath("data", "notations")))


def notation_paths() -> list[Path]:
    """Every notation specIR owns (the eight UML ones, `specir-layers`, `bpmn` and `ifml`), in file order."""
    return sorted(notations_dir().glob("*.yml"))


def owned_notations():
    """The owned notations, loaded and validated by SLDB's loader."""
    return [load_notation(path) for path in notation_paths()]


def layers_notation_path() -> Path:
    """The path of the layers notation specIR distributes (`specir/data/notations/specir-layers.yml`)."""
    return notations_dir() / "specir-layers.yml"


def layers_notation():
    """The layers notation, loaded and validated by SLDB's loader (`sldb.notations.load_notation`)."""
    return load_notation(layers_notation_path())


def notation_seeds() -> list[api.Seed]:
    """Managed document seeds of every owned notation, with SLDB's `sync_notation` payloads."""
    seeds: dict[str, api.Seed] = {}

    def add(model: str, name: str, path: Path, payload: dict[str, Any], mode: str = "managed") -> None:
        seeds.setdefault(f"{model}:{name}", api.Seed(path=path.as_posix(), mode=mode, document={"model": model, "name": name, "payload": payload}, track=True))

    # specIR's own relation types (`relation_types.yaml`, seeded as `type-*` with source and target
    # types) already declare some of these relations; seeding SLDB's empty `reltype-*` beside them
    # would shadow them in the edge check, which allows any types. Only a relation specIR does not
    # declare gets one here, and never over SLDB's own (`init_relations` seeds `references`).
    declared = {spec["name"] for spec in _data("relation_types.yaml")}
    for path in notation_paths():
        notation = load_notation(path)
        palette = notation_palette(notation, path.parent)
        if palette is not None:
            add("PaletteDoc", palette.name, PALETTES_DIR / f"{palette.name}.md", palette_payload(palette))
        for relation in notation.relations:
            if relation in declared:
                continue
            description = f"Relacion `{relation}` declarada por la notacion `{notation.name}`."
            add("RelationTypeDoc", f"reltype-{relation}", NOTATION_RELATION_TYPES_DIR / f"{relation}.md", relation_type_payload(relation, description), mode="if_missing")
        out = NOTATIONS_DIR / notation.name
        for glyph in notation.glyphs:
            add("GlyphDoc", f"{notation.name}.{glyph.id}", out / "glyphs" / f"{glyph.id}.md", glyph_payload(notation, glyph))
        for link in notation.links:
            add("LinkDoc", f"{notation.name}.{link.id}", out / "links" / f"{link.id}.md", link_payload(notation, link))
        add("NotationDoc", notation.name, out / "notation.md", notation_payload(notation, palette))
    return list(seeds.values())


@dataclass
class InstallReport:
    store: str
    registered: list[str] = field(default_factory=list)
    notations: list[str] = field(default_factory=list)
    created: list[str] = field(default_factory=list)
    rewritten: list[str] = field(default_factory=list)
    present: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


def install(store: str | Path) -> InstallReport:
    """Register specIR's models and SLDB's models it needs, and seed its relation types, rules, views and notations."""
    location = api.open_store(Path(store))
    store_path, pythonpath = location.store_path, package_pythonpath()
    report = InstallReport(store=str(store_path))
    for model in DOMAIN_MODELS:
        if not api.is_model_registered(store_path, model.__name__):
            api.add_model(store_path, model_ref(model), pythonpath=pythonpath)
            report.registered.append(model.__name__)
    if not all(api.is_model_registered(store_path, name) for name in ("RelationDoc", "RelationTypeDoc")):
        api.init_relations(store_path, pythonpath=pythonpath)
        report.registered += ["RelationDoc", "RelationTypeDoc"]
    for name, ref in SLDB_MODELS.items():
        if not api.is_model_registered(store_path, name):
            api.add_model(store_path, ref, pythonpath=pythonpath)
            report.registered.append(name)
    declaration = api.StoreDeclaration(seeds=[*relation_type_seeds(), *rule_seeds(), *view_seeds(), *notation_seeds()])
    report.notations = sorted(notation.name for notation in owned_notations())
    scaffold = api.scaffold_store(store_path, declaration=declaration, apply=True)
    if scaffold.rewritten:
        # SLDB's scaffold writes a restored file without rehashing it (as deskops.workspace notes).
        api.update_store_indexes(store_path, pythonpath)
    report.created, report.rewritten, report.present, report.conflicts = (list(scaffold.created), list(scaffold.rewritten), list(scaffold.present), list(scaffold.conflicts))
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="specir-install", description="Install specIR's domain models, relation types, rules, views and notations in an SLDB store.")
    parser.add_argument("--store", required=True, help="The store (its .sldb directory or its project).")
    args = parser.parse_args(argv)
    report = install(args.store)
    print(json.dumps(asdict(report), indent=2, ensure_ascii=False))
    return 1 if report.conflicts else 0


if __name__ == "__main__":
    sys.exit(main())
