"""Install specIR's domain types in an SLDB store, as a package of sldb.

`package_declaration()` is the whole contribution as data (a `sldb.api.PackageDeclaration`,
the contract of sldb's `docs/architecture/packages.md`): specIR's domain models and the SLDB
models its data needs, SLDB's builtin relation types as predicates, and seeds for its relation
types, rules and views (`specir/data/*.yaml`, `managed` document seeds a store keeps as its
own editable copy) and for its twelve notations (`specir/data/notations/*.yml`: the layers
notation, one glyph per domain type, the eight UML notations it owns, `ifml`, `orca` and the
BPMN notation over activity specs), loaded and validated by SLDB's loader and seeded with the
payloads SLDB's `sync_notation` writes (`sldb.api.notations`): one `NotationDoc`, its
`GlyphDoc` and `LinkDoc` documents and the `RelationTypeDoc` of its relations. The diagram
spec classes stay in SLDB (see `specir.visual.spec_models`): SLDB's own `load_spec`/
`validate_spec` union is bound to them, so specIR only re-exports them.

SLDB's builtin relation types are seeds too, with `sldb`'s own payloads: they reach a store
today through `sldb.api.init_relations`, which `install_package` does not run, so declaring
them (and as predicates) is what leaves a store installed by `sldb stores install-package
specir` with the same documents as one installed by `specir install`. Where a notation
declares a builtin relation (`contains`, `references`) the builtin payload wins, as it did
when `init_relations` wrote the file before the `if_missing` notation seed.

`specir.plugin:PLUGIN` exposes this declaration and the MCP extension under the `sldb.plugins`
entry point, and `install()` below is a thin adapter over `sldb.api.install_package`: same
store, same documents, same report counts as the installer it replaces. Nothing here
validates, renders or tracks a document: SLDB does. Running it twice changes nothing the
second time.

    python -m specir.install --store PATH/.sldb
    sldb stores install-package specir --store PATH --apply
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
from sldb.models.builtin_relation_types import BUILTIN_RELATION_TYPES, builtin_payload

from specir.models.domain import DOMAIN_MODELS
from specir.own_notations import DEFAULT_NOTATIONS_BY_TYPE, default_notation_path, notations_dir, notation_paths, own_notation_path, own_notations
from specir.visual.notation_style import load_notation, notation_palette

#: Where the seeds land in the store's project, relative to its root.
RELATION_TYPES_DIR = "specir/relation-types"
RULES_DIR = "specir/rules"
VIEWS_DIR = "specir/views"

#: SLDB's own models specIR's data needs, by name and model ref.
SLDB_MODELS = {
    "RuleDoc": "sldb.models.rule_doc:RuleDoc",
    "ViewDoc": "sldb.models.notation_models:ViewDoc",
    # The owned notations (`specir-layers`, `ifml`, `orca`, `bpmn` and the eight UML ones) are seeded as NotationDoc/GlyphDoc/LinkDoc documents.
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


#: SLDB's relation models, in the order the old installer registered (and reported) them.
RELATION_MODEL_REFS = (
    "sldb.models.relation_doc:RelationDoc",
    "sldb.models.relation_type_doc:RelationTypeDoc",
)


def builtin_relation_seeds() -> list[api.Seed]:
    """One managed document seed per builtin relation type of SLDB (what `init_relations` tracks)."""
    return [
        api.Seed(
            path=f"{NOTATION_RELATION_TYPES_DIR.as_posix()}/{spec['name']}.md",
            mode="managed",
            document={"model": "RelationTypeDoc", "name": f"reltype-{spec['name']}", "payload": builtin_payload(spec)},
            track=True,
        )
        for spec in BUILTIN_RELATION_TYPES
    ]


def package_declaration() -> api.PackageDeclaration:
    """specIR as a package of sldb, as data: models, builtin predicates and every seed.

    The twelve notations travel as seeds, not as `notations:` syncs: `sync_notation` would
    also create a `reltype-*` RelationTypeDoc beside each declared `type-*` of
    `relation_types.yaml`, which the seeded payloads here avoid on purpose."""
    builtin_names = {spec["name"] for spec in BUILTIN_RELATION_TYPES}
    notation = [
        seed
        for seed in notation_seeds()
        if not (seed.document and seed.document["model"] == "RelationTypeDoc" and seed.document["name"].removeprefix("reltype-") in builtin_names)
    ]
    return api.PackageDeclaration(
        name="specir",
        models=[model_ref(model) for model in DOMAIN_MODELS] + list(RELATION_MODEL_REFS) + list(SLDB_MODELS.values()),
        predicates={spec["name"]: {"axis": spec["axis"], "description": spec["description"]} for spec in BUILTIN_RELATION_TYPES},
        seeds=[*relation_type_seeds(), *rule_seeds(), *view_seeds(), *notation, *builtin_relation_seeds()],
    )


@dataclass
class InstallReport:
    store: str
    registered: list[str] = field(default_factory=list)
    notations: list[str] = field(default_factory=list)
    created: list[str] = field(default_factory=list)
    rewritten: list[str] = field(default_factory=list)
    present: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


def _builtin_only_seed_paths() -> set[str]:
    """Seed paths of SLDB's builtin relation types that no owned notation declares.

    The old installer reached them through `init_relations`, outside its scaffold report, so
    `install()` keeps them out of its own counts (a second install still reports the same
    169 present) while the declaration carries them for `install-package` parity."""
    declared = {spec["name"] for spec in _data("relation_types.yaml")}
    by_notations = {relation for notation in owned_notations() for relation in notation.relations} - declared
    return {
        f"{NOTATION_RELATION_TYPES_DIR.as_posix()}/{spec['name']}.md"
        for spec in BUILTIN_RELATION_TYPES
        if spec["name"] not in by_notations
    }


def install(store: str | Path) -> InstallReport:
    """Install `package_declaration()` in the store: `sldb.api.install_package`, reported as before."""
    given = Path(store).resolve()
    store_path = given if given.name == ".sldb" else given / ".sldb"
    result = api.install_package(store_path.parent, package_declaration(), apply=True)
    excluded = _builtin_only_seed_paths()
    scaffold = result.build.get("scaffold") or {}

    def kept(paths: Any) -> list[str]:
        return [path for path in paths or [] if path not in excluded]

    return InstallReport(
        store=str(store_path),
        registered=list(result.models_added),
        notations=sorted(notation.name for notation in owned_notations()),
        created=kept(scaffold.get("created")),
        rewritten=kept(scaffold.get("rewritten")),
        present=kept(scaffold.get("present")),
        conflicts=kept(result.seeds_conflicts),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="specir-install", description="Install specIR's domain models, relation types, rules, views and notations in an SLDB store.")
    parser.add_argument("--store", required=True, help="The store (its .sldb directory or its project).")
    args = parser.parse_args(argv)
    report = install(args.store)
    print(json.dumps(asdict(report), indent=2, ensure_ascii=False))
    return 1 if report.conflicts else 0


if __name__ == "__main__":
    sys.exit(main())
