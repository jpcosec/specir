"""declare_extracted over the blog store of the specir plugin, with real kimun and real git: the extracted
store becomes kimun declarations in an ignored file, with its pass in PROV, and the shapes verdict holds."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from specir.extract.to_kimun import ARCHIVO, declare_extracted

PLUGIN = Path(os.environ.get("SPECIR_WORKSPACE", "/home/jp/proyectos/SLDB_1")).parent / "kimun-plugins" / "kimun-plugin-specir"
PACKAGES = PLUGIN / "packages" / "specir"
BLOG_STORE = PLUGIN / "tests" / "fixtures" / "blog-store"


def _kimun_bin() -> str | None:
    env = os.environ.get("KIMUN_BIN")
    if env and Path(env).is_file():
        return env
    workspace = Path(os.environ.get("SPECIR_WORKSPACE", Path(__file__).resolve().parents[3]))
    repo = workspace.parent / "kimun" / "bin" / "kimun"
    if repo.is_file():
        return str(repo)
    return shutil.which("kimun")


pytestmark = pytest.mark.skipif(
    _kimun_bin() is None or not BLOG_STORE.is_dir() or not PACKAGES.is_dir(),
    reason="kimun, the blog store or the specir plugin packages are missing",
)


def _kimun(cwd: Path, *args: str) -> dict:
    p = subprocess.run([_kimun_bin(), *args, "--format", "json"], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, "KIMUN_NO_RESIDENT": "1"})
    start = p.stdout.find("{")
    assert start >= 0, f"kimun {args} gave no JSON: {p.stdout}{p.stderr}"
    return json.loads(p.stdout[start:])


def _lock(proj: Path, *ids: str) -> None:
    (proj / "kimun.lock.edn").write_text(
        "[\n" + "\n".join(f' {{:id specir/{i} :path "{PACKAGES / i}"}}' for i in ids) + "\n]\n", encoding="utf-8")


def _commit(proj: Path) -> str:
    if not (proj / ".git").exists():
        subprocess.run(["git", "init", "-q"], cwd=proj, check=True)
    subprocess.run(["git", "add", "-A"], cwd=proj, check=True)
    subprocess.run(["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-qm", "x", "--allow-empty"],
                   cwd=proj, check=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=proj, capture_output=True, text=True, check=True).stdout.strip()


def _shapes(proj: Path) -> set[tuple[str, str, str]]:
    env = _kimun(proj, "doctor")
    data = env.get("data") or env["error"]["data"]
    found = {(f["code"], f["doc"], f["detail"]) for items in data["by-severity"].values() for f in items
             if f["category"] == "shapes"}
    assert not [f for f in found if f[0] == "shapes/engine-error"], found
    return found


@pytest.fixture()
def blog(tmp_path: Path):
    store = tmp_path / "blog-store"
    shutil.copytree(BLOG_STORE, store)
    sha = _commit(store)
    proj = tmp_path / "proj"
    proj.mkdir()
    _lock(proj, "onto")
    _commit(proj)
    return store, proj, sha


def test_extracted_lives_in_ignored_declarations_with_its_pass(blog) -> None:
    store, proj, sha = blog
    report = declare_extracted(store, proj)
    assert report.read > 0 and report.declared > 0
    assert report.path == proj / ARCHIVO

    assert ARCHIVO not in subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=proj, capture_output=True,
                                         text=True, check=True).stdout
    assert ARCHIVO in (proj / ".gitignore").read_text(encoding="utf-8").splitlines()

    read = _kimun(proj, "declare", "read")
    assert read["ok"], read
    props = [p for f in read["data"]["files"] for p in f["propositions"] if p.get("context") == "specir.extraido"]
    activity = f"extraction-{sha[:12]}"
    assert any(p["r"] == "vocab.rdf/type" and p["a"].get("term") == activity and p["b"].get("term") == "vocab.prov/Activity"
               for p in props)
    assert any(p["r"] == "vocab.dcterms/identifier" and p["a"].get("term") == activity and p["b"] == f"blog-store@{sha}"
               for p in props)
    subjects = {p["a"]["term"] for p in props if isinstance(p["a"], dict) and p["a"].get("term") != activity}
    generated = {p["a"]["term"] for p in props if p["r"] == "vocab.prov/wasGeneratedBy" and p["b"].get("term") == activity}
    assert subjects and subjects == generated


def test_shapes_verdict_is_the_same_as_with_the_readers(blog, tmp_path: Path) -> None:
    store, proj, _ = blog
    with_readers = tmp_path / "with-readers"
    shutil.copytree(store, with_readers)
    _lock(with_readers, "onto", "readers")
    _commit(with_readers)
    before = _shapes(with_readers)

    declare_extracted(store, proj)
    after = _shapes(proj)
    assert after == before, f"only before: {sorted(before - after)}\nonly after: {sorted(after - before)}"


def test_second_run_gives_the_same_file(blog) -> None:
    store, proj, _ = blog
    first = declare_extracted(store, proj)
    # kimun stamps each declaration with its time; the rest of the file must be identical
    def body() -> str:
        return re.sub(r"\d{4}-\d\d-\d\dT[\d:]+Z", "<t>", (proj / ARCHIVO).read_text(encoding="utf-8"))

    text = body()
    second = declare_extracted(store, proj)
    assert body() == text
    assert (second.read, second.declared, second.pending) == (first.read, first.declared, first.pending)
    assert (proj / ".gitignore").read_text(encoding="utf-8").splitlines().count(ARCHIVO) == 1
