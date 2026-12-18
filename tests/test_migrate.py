"""scripts/migrate.sh over a minimal fake deskops: a decision, a definition and a process atom
(plus one missing atom), declared into a kimun project armed like the plugin's own tests."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "migrate.sh"
ONTO = Path(
    os.environ.get(
        "SPECIR_ONTO_PATH",
        "/home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto",
    )
)


def _kimun_bin() -> str | None:
    env = os.environ.get("KIMUN_BIN")
    if env and Path(env).is_file():
        return env
    # The repo's bin/kimun, next to the workspace: the packaged kimun on PATH may be older and lack
    # the SHACL adapter the verdict needs.
    workspace = Path(os.environ.get("SPECIR_WORKSPACE", Path(__file__).resolve().parents[2]))
    repo = workspace.parent / "kimun" / "bin" / "kimun"
    if repo.is_file():
        return str(repo)
    return shutil.which("kimun")


pytestmark = pytest.mark.skipif(
    _kimun_bin() is None or not ONTO.is_dir(), reason="kimun or the specir onto package is missing"
)

ADR = """---
id: atom-elegimos-el-camino
atom_type: atom.adr
---

# Elegimos el camino

## Context

Habia dos caminos y un plazo.

## Decision

Tomamos el primero, con "comillas" y todo.

## Consequences

El segundo queda para despues.
"""

TERM = """---
id: atom-camino
title: Camino
---

# Camino

## Answer

Una ruta entre dos puntos.
"""

PROCESS = """---
id: atom-rutina
title: Rutina
---

# Rutina

## Answer

Algo que pasa en el proceso.
"""


def _git(cwd: Path, *a: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", *a],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


def _fake_deskops(tmp_path: Path) -> Path:
    d = tmp_path / "deskops"
    (d / "desk" / "atoms" / "sub").mkdir(parents=True)
    (d / "desk" / "atoms" / "atom-elegimos-el-camino.md").write_text(ADR, encoding="utf-8")
    (d / "desk" / "atoms" / "sub" / "atom-camino.md").write_text(TERM, encoding="utf-8")
    (d / "desk" / "atoms" / "atom-rutina.md").write_text(PROCESS, encoding="utf-8")
    (d / "desk" / "atoms" / "atom-suelto.md").write_text(PROCESS.replace("atom-rutina", "atom-suelto"), encoding="utf-8")
    _git(d, "init", "-q")
    _git(d, "add", "-A")
    _git(d, "commit", "-q", "-m", "atoms")
    return d


def _lista(tmp_path: Path) -> Path:
    p = tmp_path / "grupos.yaml"
    p.write_text(
        yaml.safe_dump(
            {
                "de_proceso": ["atom-rutina"],
                "atomos": [
                    {"atom": "atom-elegimos-el-camino", "grupo": "decisión"},
                    {"atom": "atom-camino", "grupo": "definición", "segundo_grupo": "política", "duda": "es y no es"},
                    {"atom": "atom-no-esta", "grupo": "política"},
                    {"atom": "atom-vario", "grupo": "otro"},
                ],
            },
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return p


def _project(tmp_path: Path) -> Path:
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "kimun.lock.edn").write_text(f'[\n {{:id specir/onto :path "{ONTO}"}}\n]\n', encoding="utf-8")
    return proj


def test_migrate_declares_knowledge_and_reports(tmp_path: Path) -> None:
    deskops, proj, lista = _fake_deskops(tmp_path), _project(tmp_path), _lista(tmp_path)
    before = _git(deskops, "status", "--short")
    sha = _git(deskops, "rev-parse", "HEAD")
    env = {**os.environ, "KIMUN_BIN": _kimun_bin(), "KIMUN_NO_RESIDENT": "1"}

    run = subprocess.run(
        [str(SCRIPT), "--deskops", str(deskops), "--project", str(proj), "--lista", str(lista)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert run.returncode == 0, run.stdout + run.stderr

    read = subprocess.run(
        [_kimun_bin(), "declare", "read", "--format", "json"], cwd=proj, capture_output=True, text=True, env=env
    )
    out = json.loads(read.stdout[read.stdout.find("{"):])
    assert out["ok"] is True, out
    props = [p for f in out["data"]["files"] for p in f["propositions"]
             if p["context"] == "specir.conocimiento"]
    types = {p["a"]["term"]: p["b"]["term"] for p in props
             if p["r"] == "vocab.rdf/type" and not p["a"]["term"].startswith("deskops.atoms/")}
    assert types == {"elegimos-el-camino": "specir.onto/Decision", "camino": "specir.onto/Term"}
    assert not any("rutina" in json.dumps(p) for p in props)

    by = {(p["a"]["term"], p["r"]): p["b"] for p in props}
    assert by[("camino", "vocab.skos/definition")] == "Una ruta entre dos puntos."
    assert by[("elegimos-el-camino", "vocab.dcterms/description")] == 'Tomamos el primero, con "comillas" y todo.'
    assert by[("elegimos-el-camino", "specir.onto/decision-context")] == "Habia dos caminos y un plazo."
    assert by[("elegimos-el-camino", "specir.onto/decision-consequences")] == "El segundo queda para despues."
    assert by[("camino", "vocab.prov/wasDerivedFrom")] == {"term": "deskops.atoms/camino"}
    assert by[("deskops.atoms/camino", "vocab.rdf/type")] == {"term": "vocab.prov/Entity"}
    assert by[("deskops.atoms/camino", "vocab.dcterms/identifier")] == f"deskops:desk/atoms/sub/atom-camino.md@{sha}"
    assert by[("camino", "vocab.skos/inScheme")] == {"term": "specir.onto/Vocabulario"}
    assert ("elegimos-el-camino", "vocab.skos/inScheme") not in by
    assert not [p for p in props if p["r"] == "vocab.dcterms/source"]
    assert by[("camino", "specir.onto/spec-status")] == {"term": "specir.onto/por-implementar"}

    informe = (proj / "kimun" / "specir" / "migrate-informe.md").read_text(encoding="utf-8")
    assert "## Mudados: 2" in informe
    assert "- Decision: 1" in informe and "- Term: 1" in informe
    assert "## No mudados: 2" in informe
    assert "atom-no-esta" in informe and "no se encuentra" in informe
    assert "atom-vario" in informe and "grupo 'otro'" in informe
    assert "## De proceso (quedan como pills en deskops): 1" in informe and "atom-rutina" in informe
    assert "## Sin fila en la lista (no se mudan hasta tener grupo): 1" in informe and "`atom-suelto`" in informe
    assert "## Dudosos para revision de una persona: 1" in informe and "atom-camino`: definición / política" in informe

    assert _git(deskops, "status", "--short") == before


def test_migrate_origen_specir_prefixes_the_origin_and_skips_id_clashes(tmp_path: Path) -> None:
    deskops, proj, lista = _fake_deskops(tmp_path), _project(tmp_path), _lista(tmp_path)
    specir = tmp_path / "specir"
    (specir / "desk" / "atoms").mkdir(parents=True)
    (specir / "desk" / "atoms" / "atom-camino.md").write_text(TERM, encoding="utf-8")
    (specir / "desk" / "atoms" / "atom-otro-camino.md").write_text(
        TERM.replace("atom-camino", "atom-otro-camino").replace("Camino", "Otro camino"), encoding="utf-8"
    )
    _git(specir, "init", "-q")
    _git(specir, "add", "-A")
    _git(specir, "commit", "-q", "-m", "atoms")
    sha = _git(specir, "rev-parse", "HEAD")
    lista_specir = tmp_path / "grupos-specir.yaml"
    lista_specir.write_text(
        yaml.safe_dump(
            {
                "de_proceso": [],
                "atomos": [
                    {"atom": "atom-camino", "grupo": "definición"},
                    {"atom": "atom-otro-camino", "grupo": "definición"},
                ],
            },
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    env = {**os.environ, "KIMUN_BIN": _kimun_bin(), "KIMUN_NO_RESIDENT": "1"}
    first = subprocess.run(
        [str(SCRIPT), "--checkout", str(deskops), "--project", str(proj), "--lista", str(lista)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert first.returncode == 0, first.stdout + first.stderr
    second = subprocess.run(
        [str(SCRIPT), "--checkout", str(specir), "--origen", "specir", "--project", str(proj),
         "--lista", str(lista_specir)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert second.returncode == 0, second.stdout + second.stderr

    read = subprocess.run(
        [_kimun_bin(), "declare", "read", "--format", "json"], cwd=proj, capture_output=True, text=True, env=env
    )
    out = json.loads(read.stdout[read.stdout.find("{"):])
    assert out["ok"] is True, out
    props = [p for f in out["data"]["files"] for p in f["propositions"] if p["context"] == "specir.conocimiento"]
    by = {(p["a"]["term"], p["r"]): p["b"] for p in props}
    assert by[("otro-camino", "vocab.prov/wasDerivedFrom")] == {"term": "specir.atoms/otro-camino"}
    assert by[("specir.atoms/otro-camino", "vocab.dcterms/identifier")] == (
        f"specir:desk/atoms/atom-otro-camino.md@{sha}"
    )
    # the clash keeps what came first: deskops
    assert by[("camino", "vocab.prov/wasDerivedFrom")] == {"term": "deskops.atoms/camino"}
    assert ("specir.atoms/camino", "vocab.rdf/type") not in by

    informe = (proj / "kimun" / "specir" / "migrate-informe-specir.md").read_text(encoding="utf-8")
    assert "## Mudados: 1" in informe and "## No mudados: 1" in informe
    assert "atom-camino`: ya existe un término con ese id" in informe


PLUGIN = Path(
    os.environ.get("SPECIR_PLUGIN_PATH", "/home/jp/proyectos/kimun-plugins/kimun-plugin-specir")
)
BLOG_STORE = PLUGIN / "tests" / "fixtures" / "blog-store"


def _kimun_json(cwd: Path, *a: str) -> dict:
    p = subprocess.run([_kimun_bin(), *a, "--format", "json"], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, "KIMUN_NO_RESIDENT": "1"})
    return json.loads(p.stdout[p.stdout.find("{"):])


def _shapes(proj: Path) -> set[tuple[str, str, str]]:
    env = _kimun_json(proj, "doctor")
    data = env.get("data") or env["error"]["data"]
    return {(f["code"], f["doc"], f["detail"]) for items in data["by-severity"].values() for f in items
            if f["category"] == "shapes"}


@pytest.mark.skipif(not BLOG_STORE.is_dir(), reason="the plugin's blog store fixture is missing")
def test_migrate_spec_declares_the_read_propositions_and_keeps_the_shapes_verdict(tmp_path: Path) -> None:
    """The blog store (the plugin's fixture, copied; the plugin is not touched): `--spec` declares what the
    readers read into kimun/specir/spec.clj, and doctor gives the same shapes findings reading the store
    and, on a second copy without the readers, reading the declared forms."""
    proj = tmp_path / "blog"
    shutil.copytree(BLOG_STORE, proj)
    plugin_pkgs = PLUGIN / "packages" / "specir"
    (proj / "kimun.lock.edn").write_text(
        f'[\n {{:id specir/onto :path "{plugin_pkgs / "onto"}"}}\n'
        f' {{:id specir/readers :path "{plugin_pkgs / "readers"}"}}\n]\n', encoding="utf-8")
    _git(proj, "init", "-q")
    _git(proj, "add", "-A")
    _git(proj, "commit", "-q", "-m", "store")
    read = _kimun_json(proj, "declare", "read")["data"]["read-propositions"]
    before = _shapes(proj)
    assert before  # the blog store has its one alert, so the comparison is not empty

    env = {**os.environ, "KIMUN_BIN": _kimun_bin(), "KIMUN_NO_RESIDENT": "1"}
    run = subprocess.run([str(SCRIPT), "--spec", "--project", str(proj)],
                         capture_output=True, text=True, env=env, check=False)
    assert run.returncode == 0, run.stdout + run.stderr

    informe = (proj / "kimun" / "specir" / "migrate-informe-spec.md").read_text(encoding="utf-8")
    m = re.search(r"leidas (\d+), unicas (\d+) \(repetidas (\d+)\), declaradas (\d+), pendientes (\d+)", informe)
    assert m, informe
    leidas, _, _, declaradas, pendientes = map(int, m.groups())
    assert leidas == len(read)
    assert declaradas == leidas - pendientes
    assert "IGUALES" in informe

    sin = tmp_path / "blog-sin-readers"
    assert "specir/readers" not in (sin / "kimun.lock.edn").read_text(encoding="utf-8")
    declared = _kimun_json(sin, "declare", "read")["data"]
    assert declared["read-propositions"] == []
    spec = [p for f in declared["files"] for p in f["propositions"] if p["context"] == "specir.spec"]
    assert len({(p["r"], json.dumps(p["a"]), json.dumps(p["b"])) for p in spec}) == leidas - m_rep(informe) - pendientes
    assert _shapes(sin) == before


def m_rep(informe: str) -> int:
    return int(re.search(r"repetidas (\d+)", informe).group(1))
