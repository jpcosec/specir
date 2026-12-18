"""End to end: deskops closes a task with `spec:capability-x`, specIR reads the note, kimun shows the result.

Everything is real (deskops CLI, git, kimun, `specir closeout-notice`) in temporary directories. The only
stand-in is the ritual's LLM reviewer: a `pi`/`claude` executable that prints a fixed review, the same one
deskops' own acceptance test uses (tests/aceptacion_impl/conftest.py FAKE_PI)."""

from __future__ import annotations

import hashlib
import json
import os
import re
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
DESKOPS = shutil.which("deskops")
FAKE_PI = """#!/usr/bin/env python3
print(
    "REFORMULACION\\n"
    "Propósito: revisar el encargo.\\n"
    "AMBIGUEDADES: ninguna.\\n"
    "DRY-RUN: leer, proponer, validar, sin ejecutar.\\n"
    "FUTURO: otro nodo o un humano."
)
"""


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
    _kimun_bin() is None or not ONTO.is_dir() or DESKOPS is None,
    reason="kimun, the specir onto package or deskops is missing",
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


def _deskops(cwd: Path, env: dict[str, str], *argv: str) -> subprocess.CompletedProcess[str]:
    r = subprocess.run([DESKOPS, *argv], cwd=cwd, capture_output=True, text=True, env=env)
    assert r.returncode == 0, f"deskops {' '.join(argv)} -> {r.returncode}\n{r.stdout}\n{r.stderr}"
    return r


def _desk_repo(path: Path, env: dict[str, str]) -> None:
    path.mkdir(parents=True)
    _git(path, "init", "-q", "-b", "main")
    _git(path, "config", "user.email", "test@example.com")
    _git(path, "config", "user.name", "Test")
    (path / "seed.txt").write_text("seed\n", encoding="utf-8")
    _deskops(path, env, "init", ".")
    (path / ".gitignore").write_text(".deskops.log\n.sldb_cache/\n.sldb/runtime/\n.sldb/core/\n", encoding="utf-8")
    _git(path, "add", "-A")
    _git(path, "commit", "-q", "-m", "init")


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("KIMUN_BIN", _kimun_bin())
    monkeypatch.setenv("KIMUN_NO_RESIDENT", "1")


@pytest.fixture
def kimun_project(tmp_path: Path) -> Path:
    """A kimun project under git that declares capability-x (as the `world` fixture of test_closeout_notice)."""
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
    _kimun(proj, "edit", spec, "--edits", "[{:old \"(ns specir.spec)\" :new \"%s\"}]" % ns, "--expected-hash", h)
    _kimun(proj, "declare", "remove", "--to", spec, seed)
    _kimun(proj, "declare", "add", "--to", spec, "(vocab.rdf/type capability-x specir.onto/Capability)")
    _git(proj, "add", "-A")
    _git(proj, "commit", "-q", "-m", "spec")
    return proj


def test_deskops_closes_and_specir_declares_in_kimun(tmp_path: Path, kimun_project: Path, monkeypatch, capsys):
    # deskops isolates HOME in its own acceptance suite; so do we (no ~/.sldb touched).
    home = tmp_path / "home"
    home.mkdir()
    (home / ".gitconfig").write_text("[user]\n\tname = Deskops Test\n\temail = test@example.com\n", encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("pi", "claude"):
        fake = bin_dir / name
        fake.write_text(FAKE_PI, encoding="utf-8")
        fake.chmod(0o755)
    env = {**os.environ, "HOME": str(home), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}

    origin = tmp_path / "origin"
    target = tmp_path / "specir-repo"
    _desk_repo(origin, env)
    (origin / "tests").mkdir()
    (origin / "tests" / "test_cap.py").write_text("def test_cap(): pass\n", encoding="utf-8")
    _git(origin, "add", "tests/test_cap.py")
    _git(origin, "commit", "-q", "-m", "seed test")
    _desk_repo(target, env)
    _deskops(origin, env, "repo", "register", "specir", str(target))

    _deskops(
        origin, env, "add", "task", "--title", "Implementa cap", "--goal", "objetivo", "--scope", "alcance",
        "--validation", "python -m pytest -q tests/test_cap.py", "--task-type", "task.external",
        json.dumps({"references": ["https://example.com/tarea-externa", "tests/test_cap.py", "spec:capability-x"]}),
    )
    task_id = "task-implementa-cap"
    out = _deskops(origin, env, "review", "preflight", task_id, "--run", "e2e-preflight").stdout
    review_id = next(ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("review:"))
    _deskops(origin, env, "review", "dispose", review_id, "--verdict", "accepted", "--reason", "sin ambigüedad")
    _deskops(origin, env, "advance", "task", task_id)
    _deskops(origin, env, "advance", "task", task_id)
    _deskops(origin, env, "closeout", "verify", "--task", task_id)
    closed = json.loads(_deskops(
        origin, env, "closeout", "commit", "--task", task_id, "--no-run", "--reason", "e2e", "--format", "json",
        "--paths", f"desk/tasks/{task_id}.md", f"desk/reviews/{task_id}",
    ).stdout)
    assert closed["spec_notice"]["ok"] is True, closed["spec_notice"]

    notes = [p for p in (target / "desk" / "inbox").glob("*.md") if f"cerrada: {task_id}" in p.read_text(encoding="utf-8")]
    assert len(notes) == 1
    note = notes[0]
    print("NOTA REAL:\n" + note.read_text(encoding="utf-8"))
    sha = closed["commit"]
    name = re.search(r"^commit: repo-([^:\s]+):" + re.escape(sha), note.read_text(encoding="utf-8"), re.M).group(1)

    monkeypatch.chdir(target)
    res = CliRunner().invoke(main, ["closeout-notice", str(note), "--project", str(kimun_project), "--repo", f"{name}={origin}"])
    print("SALIDA closeout-notice (exit %s):\n%s" % (res.exit_code, res.output))
    assert res.exit_code == 0, res.output

    out = _kimun(kimun_project, "declare", "read")
    props = [p for f in out["data"]["files"] for p in f["propositions"] if p["context"] == "specir.spec"]
    by = {(p["r"], p["a"]["term"]): p["b"] for p in props}
    assert by[("specir.onto/verified-at", "capability-x")] == sha
    idents = {p["b"] for p in props if p["r"] == "vocab.dcterms/identifier"}
    assert f"{name}:tests/test_cap.py@{sha}" in idents
