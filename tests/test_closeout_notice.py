"""specir closeout-notice over a real kimun project and real git repos (no mocks)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner

from specir.cli import main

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
    workspace = Path(os.environ.get("SPECIR_WORKSPACE", Path(__file__).resolve().parents[2]))
    repo = workspace.parent / "kimun" / "bin" / "kimun"
    if repo.is_file():
        return str(repo)
    return shutil.which("kimun")


pytestmark = pytest.mark.skipif(
    _kimun_bin() is None or not ONTO.is_dir(), reason="kimun or the specir onto package is missing"
)


def _git(cwd: Path, *a: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", *a],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


def _kimun(cwd: Path, *a: str) -> dict:
    p = subprocess.run(
        [_kimun_bin(), *a, "--format", "json"], cwd=cwd, capture_output=True, text=True,
        env={**os.environ, "KIMUN_NO_RESIDENT": "1"},
    )
    out = json.loads(p.stdout[p.stdout.find("{"):])
    assert out["ok"] is True, out
    return out


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("KIMUN_BIN", _kimun_bin())
    monkeypatch.setenv("KIMUN_NO_RESIDENT", "1")


@pytest.fixture
def world(tmp_path: Path, monkeypatch):
    """A kimun project under git that declares capability-x, and a repo whose commit has tests/test_x.py."""
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "kimun.lock.edn").write_text(f'[\n {{:id specir/onto :path "{ONTO}"}}\n]\n', encoding="utf-8")
    _git(proj, "init", "-q")
    spec = "kimun/specir/spec.clj"
    seed = '(relation closeout-semilla "semilla" {:kind :property})'
    _kimun(proj, "declare", "add", "--to", spec, "--context", "specir.spec", seed)
    f = proj / spec
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    ns = (
        "(ns specir.spec (:require [specir.onto :as specir.onto] [vocab.rdf :as vocab.rdf] "
        "[vocab.dcterms :as vocab.dcterms] [vocab.prov :as vocab.prov]))"
    )
    edits = "[{:old \"(ns specir.spec)\" :new \"%s\"}]" % ns
    _kimun(proj, "edit", spec, "--edits", edits, "--expected-hash", h)
    _kimun(proj, "declare", "remove", "--to", spec, seed)
    _kimun(proj, "declare", "add", "--to", spec, "(vocab.rdf/type capability-x specir.onto/Capability)")
    _git(proj, "add", "-A")
    _git(proj, "commit", "-q", "-m", "spec")

    repo = tmp_path / "repo"
    (repo / "tests").mkdir(parents=True)
    (repo / "tests" / "test_x.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "x")
    sha = _git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)
    return proj, repo, sha


def _note(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "nota.md"
    p.write_text(
        "---\nkind: suggestion\nsender_project: deskops\ntarget_project: specir\nstatus: open\n---\n\n"
        "# cerrada: task-x\n\n" + body,
        encoding="utf-8",
    )
    return p


def _body(sha: str, *, tests=("tests/test_x.py",), implements=("capability-x",), extra="") -> str:
    lines = ["task: task-x", f"commit: {sha}", "tests:"]
    lines += [f"- {t}" for t in tests] or ["[]"]
    lines += ["materializations: []", "implements:"] + [f"- {i}" for i in implements]
    return "\n".join(lines) + "\n" + extra


def _declared(proj: Path) -> list[dict]:
    out = _kimun(proj, "declare", "read")
    return [p for f in out["data"]["files"] for p in f["propositions"] if p["context"] == "specir.spec"]


def _run(note: Path, proj: Path, *extra: str):
    return CliRunner().invoke(main, ["closeout-notice", str(note), "--project", str(proj), *extra])


def test_good_notice_declares_verified_at_and_evidence(world, tmp_path):
    proj, repo, sha = world
    res = _run(_note(tmp_path, _body(sha)), proj, "--repo", f"repo={repo}")
    assert res.exit_code == 0, res.output
    assert f"declarado: capability-x verified-at {sha}" in res.output
    by = {(p["r"], p["a"]["term"]): p["b"] for p in _declared(proj)}
    assert by[("specir.onto/verified-at", "capability-x")] == sha
    ev = by[("specir.onto/evidenced-by", "capability-x")]["term"]
    assert ev == "evidence-" + hashlib.sha1(f"tests/test_x.py@{sha}".encode()).hexdigest()[:12]
    assert by[("vocab.rdf/type", ev)] == {"term": "vocab.prov/Entity"}
    assert by[("vocab.dcterms/identifier", ev)] == f"repo:tests/test_x.py@{sha}"
    assert by[("vocab.prov/wasGeneratedBy", ev)] == {"term": "closeout-task-x"}
    assert by[("vocab.rdf/type", "closeout-task-x")] == {"term": "vocab.prov/Activity"}
    assert by[("vocab.dcterms/identifier", "closeout-task-x")] == "task-x"


def test_new_commit_replaces_the_old_verified_at(world, tmp_path):
    proj, repo, sha = world
    assert _run(_note(tmp_path, _body(sha)), proj).exit_code == 0
    (repo / "tests" / "test_y.py").write_text("def test_y():\n    pass\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "y")
    sha2 = _git(repo, "rev-parse", "HEAD")
    res = _run(_note(tmp_path, _body(sha2, tests=("tests/test_y.py",))), proj)
    assert res.exit_code == 0, res.output
    verified = [p["b"] for p in _declared(proj) if p["r"] == "specir.onto/verified-at"]
    assert verified == [sha2]


def test_test_missing_from_the_commit_is_rejected_with_reason(world, tmp_path):
    proj, repo, sha = world
    res = _run(_note(tmp_path, _body(sha, tests=("tests/test_x.py", "tests/test_nada.py"))), proj)
    assert res.exit_code == 1, res.output
    assert "rechazado: tests/test_nada.py: el test no está en el commit" in res.output
    assert not [p for p in _declared(proj) if p["r"] == "specir.onto/verified-at"]


def test_unknown_commit_is_rejected(world, tmp_path):
    proj, repo, sha = world
    res = _run(_note(tmp_path, _body("0" * 40)), proj)
    assert res.exit_code == 1
    assert "rechazado: capability-x: el commit" in res.output


def test_missing_element_is_rejected(world, tmp_path):
    proj, repo, sha = world
    res = _run(_note(tmp_path, _body(sha, implements=("capability-x", "capability-y"))), proj)
    assert res.exit_code == 1, res.output
    assert "rechazado: capability-y: no existe en specir.spec" in res.output
    assert f"declarado: capability-x verified-at {sha}" in res.output
    assert not [p for p in _declared(proj) if "capability-y" in json.dumps(p)]


def test_extra_key_exits_2(world, tmp_path):
    proj, repo, sha = world
    res = _run(_note(tmp_path, _body(sha, extra="otra: 1\n")), proj)
    assert res.exit_code == 2
    assert "sobran: otra" in res.output


def test_missing_key_and_empty_implements_exit_2(world, tmp_path):
    proj, repo, sha = world
    res = _run(_note(tmp_path, f"task: task-x\ncommit: {sha}\ntests: []\nimplements:\n- capability-x\n"), proj)
    assert res.exit_code == 2 and "faltan: materializations" in res.output
    res = _run(_note(tmp_path, f"task: task-x\ncommit: {sha}\ntests: []\nmaterializations: []\nimplements: []\n"), proj)
    assert res.exit_code == 2


def test_a_test_of_a_third_repo_is_checked_at_its_head(world, tmp_path):
    """Contract (decisiones.md): a test of another repo goes as repo-<name>:<path>, with no sha of its
    own; it is checked at that repo's HEAD and the evidence names that sha."""
    proj, repo, sha = world
    other = tmp_path / "graph-ui"
    (other / "tests").mkdir(parents=True)
    (other / "tests" / "e2e_x.py").write_text("def test_e2e():\n    pass\n", encoding="utf-8")
    _git(other, "init", "-q")
    _git(other, "add", "-A")
    _git(other, "commit", "-q", "-m", "x")
    head = _git(other, "rev-parse", "HEAD")
    body = _body(sha, tests=("tests/test_x.py", "repo-graph-ui:tests/e2e_x.py"))
    res = _run(_note(tmp_path, body), proj, "--repo", f"repo={repo}", "--repo", f"graph-ui={other}")
    assert res.exit_code == 0, res.output
    ids = {p["b"] for p in _declared(proj) if p["r"] == "vocab.dcterms/identifier"}
    assert f"graph-ui:tests/e2e_x.py@{head}" in ids
    missing = _body(sha, tests=("repo-graph-ui:tests/no_existe.py",))
    res = _run(_note(tmp_path, missing), proj, "--repo", f"repo={repo}", "--repo", f"graph-ui={other}")
    assert res.exit_code == 1 and "el test no está en graph-ui" in res.output, res.output
