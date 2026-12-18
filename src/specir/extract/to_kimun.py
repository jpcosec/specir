"""Declare what the extractors wrote into an sldb store as kimun declarations in an ignored file.

The readers of kimun-plugin-specir only see the files git lists, so the extracted store is read on a
throwaway git copy; the propositions they return are declared in `kimun/specir/extraido.clj` of the
project (context `specir.extraido`), which `.gitignore` hides. Every subject also points, with
`prov:wasGeneratedBy`, to a `prov:Activity` that names the extraction (repo and commit). The pass
regenerates the whole file each time. Nothing here writes a .clj by hand: kimun does."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

ARCHIVO = "kimun/specir/extraido.clj"
CONTEXTO = "specir.extraido"
_GIT = ["git", "-c", "user.email=specir@example.invalid", "-c", "user.name=specir"]
_FIXED_PREFIXES = ("vocab.prov", "vocab.rdf", "vocab.dcterms")


@dataclass
class Report:
    read: int = 0
    declared: int = 0
    pending: list[tuple[str, str]] = field(default_factory=list)
    path: Path | None = None


def _kimun_bin() -> str:
    env = os.environ.get("KIMUN_BIN")
    if env and Path(env).is_file():
        return env
    found = shutil.which("kimun")
    if not found:
        raise ValueError("no kimun binary ($KIMUN_BIN or kimun on PATH)")
    return found


def _kimun(cwd: Path, *args: str) -> dict:
    p = subprocess.run([_kimun_bin(), *args, "--format", "json"], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, "KIMUN_NO_RESIDENT": "1"})
    start = p.stdout.find("{")
    if start < 0:
        return {"ok": False, "error": {"message": (p.stderr or p.stdout).strip()[:300]}}
    return json.loads(p.stdout[start:])


def _edn(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _lock_paths(project: Path) -> dict[str, Path]:
    lock = project / "kimun.lock.edn"
    if not lock.is_file():
        return {}
    out = {}
    for m in re.finditer(r'\{:id\s+(\S+)\s+:path\s+"([^"]*)"\}', lock.read_text(encoding="utf-8")):
        p = Path(m.group(2))
        out[m.group(1)] = p if p.is_absolute() else (project / p).resolve()
    return out


def _plugin_package(project: Path, pkg: str) -> Path:
    """Where a specir package lives: the project's lock first, then $KIMUN_PLUGIN_SPECIR, then the workspace."""
    from_lock = _lock_paths(project).get(f"specir/{pkg}")
    if from_lock and from_lock.is_dir():
        return from_lock
    env = os.environ.get("KIMUN_PLUGIN_SPECIR")
    workspace = os.environ.get("SPECIR_WORKSPACE")
    candidates = []
    if env:
        candidates.append(Path(env) / pkg)
    if workspace:
        candidates.append(Path(workspace).parent / "kimun-plugins" / "kimun-plugin-specir" / "packages" / "specir" / pkg)
    for c in candidates:
        if c.is_dir():
            return c
    raise ValueError(f"cannot find the specir/{pkg} package: not in {project}/kimun.lock.edn, "
                     f"$KIMUN_PLUGIN_SPECIR or <SPECIR_WORKSPACE>/../kimun-plugins/kimun-plugin-specir/packages/specir")


def _term(x) -> str | None:
    """A {"term": X} goes as a symbol; a literal as EDN. None when it cannot be written."""
    if isinstance(x, dict):
        t = x.get("term")
        return t if isinstance(t, str) and t and not re.search(r'[\s()\[\]{}",;`~^@\\]', t) else None
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return json.dumps(x)
    if isinstance(x, str):
        return _edn(x)
    return None


def _prefixes(props: list[dict]) -> list[str]:
    out = set(_FIXED_PREFIXES)
    for p in props:
        for x in (p["r"], p["a"].get("term") if isinstance(p["a"], dict) else None,
                  p["b"].get("term") if isinstance(p["b"], dict) else None):
            if x and "/" in x:
                out.add(x.rsplit("/", 1)[0])
    return sorted(out)


def _read_store(store: Path, project: Path) -> list[dict]:
    """The read-propositions the readers give for the store, read on a throwaway copy under git."""
    onto, readers = _plugin_package(project, "onto"), _plugin_package(project, "readers")
    with tempfile.TemporaryDirectory(prefix="specir-extraido-") as tmp:
        work = Path(tmp)
        for rel in ("specir/extracted", "specir/anchors", ".sldb/store.yaml"):
            src = store / rel
            if src.is_dir():
                shutil.copytree(src, work / rel)
            elif src.is_file():
                (work / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, work / rel)
        (work / "kimun.lock.edn").write_text(
            f'[\n {{:id specir/onto :path "{onto}"}}\n {{:id specir/readers :path "{readers}"}}\n]\n', encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=work, check=True)
        subprocess.run(["git", "add", "-A"], cwd=work, check=True)
        subprocess.run([*_GIT, "commit", "-qm", "store"], cwd=work, check=True, capture_output=True)
        r = _kimun(work, "declare", "read")
        if not r.get("ok"):
            raise ValueError(f"declare read failed on the store: {r}")
        return r["data"]["read-propositions"]


def _create_file(project: Path, ns: str) -> None:
    """Create the file with its full (ns ...) through kimun: seed, kimun edit, remove the seed."""
    f = project / ARCHIVO
    if f.exists():
        f.unlink()  # a generated file: the pass rewrites it whole
    seed = '(relation extraido-semilla "semilla de specir extract kimun" {:kind :property})'
    r = _kimun(project, "declare", "add", "--to", ARCHIVO, "--context", CONTEXTO, seed)
    if not r.get("ok"):
        raise ValueError(f"cannot create {ARCHIVO}: {r}")
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    edits = "[{:old %s :new %s}]" % (_edn(f"(ns {CONTEXTO})"), _edn(ns))
    r = _kimun(project, "edit", ARCHIVO, "--edits", edits, "--expected-hash", h)
    if not r.get("ok"):
        raise ValueError(f"cannot complete the ns of {ARCHIVO}: {r}")
    r = _kimun(project, "declare", "remove", "--to", ARCHIVO, seed)
    if not r.get("ok"):
        raise ValueError(f"cannot remove the seed: {r}")


def _ignore(project: Path) -> None:
    gi = project / ".gitignore"
    text = gi.read_text(encoding="utf-8") if gi.is_file() else ""
    if ARCHIVO not in text.splitlines():
        gi.write_text(text + ("" if not text or text.endswith("\n") else "\n") + ARCHIVO + "\n", encoding="utf-8")


def _commit_of(store: Path, commit: str | None) -> str:
    if commit:
        return commit
    p = subprocess.run(["git", "-C", str(store), "rev-parse", "HEAD"], capture_output=True, text=True)
    if p.returncode != 0:
        raise ValueError(f"{store} is not under git and no --commit was given")
    return p.stdout.strip()


def declare_extracted(store: str | Path, project: str | Path, *, commit: str | None = None) -> Report:
    """Declare in `<project>/kimun/specir/extraido.clj` what the readers read from `store`, plus the pass."""
    store, project = Path(store).resolve(), Path(project).resolve()
    sha = _commit_of(store, commit)
    props = _read_store(store, project)
    report = Report(read=len(props), path=project / ARCHIVO)

    seen: set[str] = set()
    by_subject: dict[str, list[str]] = {}
    repeated = 0
    for p in props:
        a, b = _term(p["a"]), _term(p["b"])
        form = f"({p['r']} {a} {b})" if a and b and "/" in p["r"] else None
        if form is None:
            report.pending.append((json.dumps({k: p[k] for k in ("r", "a", "b")}, ensure_ascii=False),
                                   "cannot be written as a form"))
            continue
        if form in seen:
            repeated += 1
            continue
        seen.add(form)
        by_subject.setdefault(a, []).append(form)

    activity = f"extraction-{sha[:12]}"
    head = [f"(vocab.rdf/type {activity} vocab.prov/Activity)",
            f"(vocab.dcterms/identifier {activity} {_edn(f'{store.name}@{sha}')})"]
    for subject, forms in by_subject.items():
        if re.match(r"^[A-Za-z_]", subject):
            forms.append(f"(vocab.prov/wasGeneratedBy {subject} {activity})")

    ns = "(ns %s (:require %s))" % (CONTEXTO, " ".join(f"[{x} :as {x}]" for x in _prefixes(props)))
    _create_file(project, ns)
    _ignore(project)

    def attempt(forms: list[str]) -> str | None:
        r = _kimun(project, "declare", "add", "--to", ARCHIVO, forms[0] if len(forms) == 1 else "(do " + " ".join(forms) + ")")
        return None if r.get("ok") else (r.get("error") or {}).get("message", "error without message")

    groups = [head, *by_subject.values()]
    everything = [f for g in groups for f in g]
    if attempt(everything) is None:
        report.declared = len(seen) + repeated
        return report
    # the single (do ...) did not go in: retry by subject, then form by form
    _create_file(project, ns)
    declared = repeated
    for forms in groups:
        failure = attempt(forms)
        if failure is None:
            declared += len(forms)
            continue
        for f in forms:
            m = attempt([f])
            if m is None:
                declared += 1
            else:
                report.pending.append((f, m))
    report.declared = declared
    return report
