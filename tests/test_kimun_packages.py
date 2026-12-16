"""Acceptance tests for `specIR` Kimun packages (`specir/onto` Ring 1 and `specir/views` Ring 3)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytest.skip("kimun está congelado (2026-12-07)", allow_module_level=True)

REPO_ROOT = Path(__file__).resolve().parents[1]
SLDB_KIMUN_SRC = REPO_ROOT.parent / "sldb" / "src"

if str(SLDB_KIMUN_SRC) not in sys.path:
    sys.path.insert(0, str(SLDB_KIMUN_SRC))
if str(REPO_ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "tools"))

from compile_kimun_packages import (  # noqa: E402
    compile_specir_onto,
    discover_specir_models,
    load_specir_relation_types,
    render_views_manifest,
)


def _kimun_bin() -> str | None:
    local = Path.home() / ".local" / "bin" / "kimun"
    if local.is_file():
        return str(local)
    return shutil.which("kimun")


def _run_kimun(cwd: Path, *args: str) -> dict:
    bin_path = _kimun_bin()
    assert bin_path is not None
    proc = subprocess.run(
        [bin_path, *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"kimun {' '.join(args)} failed ({proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    return json.loads(proc.stdout)


def test_specir_onto_compilation_matches_committed_and_tracks_lost() -> None:
    models = discover_specir_models()
    assert len(models) == 16

    rel_types = load_specir_relation_types()
    assert len(rel_types) == 16

    p1 = compile_specir_onto()
    p2 = compile_specir_onto()
    assert p1 == p2

    onto_dir = REPO_ROOT / "kimun" / "packages" / "specir" / "onto"
    onto_text = (onto_dir / "src" / "specir" / "onto.clj").read_text(encoding="utf-8")
    assert (onto_dir / "pkg.edn").read_text(encoding="utf-8") == p1.pkg_edn
    assert onto_text == p1.clojure_text
    assert ':default-prefix "specir"' in p1.pkg_edn

    for expected_rel in (
        "belongs-to",
        "navigates-to",
        "has-attribute",
        "relates-to",
        "triggers",
        "invokes",
        "handled-by",
        "executes",
        "governed-by",
        "transitions",
        "writes",
        "persisted-in",
        "bound-to",
        "field-of",
        "accepted-by",
        "depends-on",
    ):
        assert f"(relation {expected_rel} " in onto_text

    assert sorted(x["name"] for x in p1.lost) == ["_audience", "_provenance"]
    assert all(x["what"] == "pydantic-validator" for x in p1.lost)

    views_dir = REPO_ROOT / "kimun" / "packages" / "specir" / "views"
    assert (views_dir / "pkg.edn").read_text(encoding="utf-8") == render_views_manifest(
        views_dir / "src" / "specir" / "views.clj"
    )


@pytest.mark.skipif(_kimun_bin() is None, reason="kimun binary not installed")
def test_specir_packages_pass_kimun_pkg_check_and_declare_read() -> None:
    chk = _run_kimun(REPO_ROOT, "pkg", "check")
    assert chk["ok"] is True
    assert chk["data"]["findings"] == []
    assert chk["data"]["by-origin"]["project"] >= 2
    order = chk["data"]["order"]
    assert "specir/onto" in order
    assert "specir/views" in order
    assert order.index("specir/onto") < order.index("specir/views")

    rd = _run_kimun(REPO_ROOT, "declare", "read")
    assert rd["ok"] is True
    files = {f["context"]: f for f in rd["data"]["files"]}
    assert "specir.onto" in files
    assert "specir.views" in files
    rdf_types = [p for p in files["specir.onto"]["propositions"] if p["r"] == "vocab.rdf/type"]
    assert len(rdf_types) >= 14
    assert set(files["specir.views"].get("views", {}).keys()) >= {"capabilities", "trace-chain", "piece-deps"}
    assert set(files["specir.views"].get("hooks", {}).keys()) >= {
        "action-invokes-api",
        "interface-field-served",
        "capability-has-test",
        "no-graph-ui-pron-dep",
    }


@pytest.mark.skipif(_kimun_bin() is None, reason="kimun binary not installed")
def test_specir_locked_plugins_query_cross_layer_chain_via_resident(tmp_path: Path) -> None:
    shm = Path("/dev/shm")
    use_shm = shm.is_dir() and shutil.disk_usage(shm).free > 512 * 1024 * 1024
    base = shm if use_shm else Path("/tmp")
    proj = base / f"specir-pkg-e2e-{os.getpid()}"
    rdir = base / f"sr-{os.getpid()}"
    shutil.rmtree(proj, ignore_errors=True)
    shutil.rmtree(rdir, ignore_errors=True)

    onto_dir = REPO_ROOT / "kimun" / "packages" / "specir" / "onto"
    views_dir = REPO_ROOT / "kimun" / "packages" / "specir" / "views"
    onto_sha = compile_specir_onto().sha256

    (proj / "kimun").mkdir(parents=True, exist_ok=True)
    (proj / "kimun.lock.edn").write_text(
        f'[{{:id specir/onto :path "{onto_dir}" :sha256 "{onto_sha}"}}\n'
        f' {{:id specir/views :path "{views_dir}"}}]\n',
        encoding="utf-8",
    )
    (proj / "kimun" / "domain.clj").write_text(
        "(ns app.specir (:require [specir.onto :as s] [vocab.rdf :as rdf]))\n"
        "(rdf/type btn-save specir.onto/InterfaceControlDoc)\n"
        "(rdf/type act-save specir.onto/InterfaceActionDoc)\n"
        "(rdf/type api-save specir.onto/ApiOperationDoc)\n"
        "(rdf/type hdl-save specir.onto/HandlerDoc)\n"
        "(rdf/type op-save specir.onto/DomainOperationDoc)\n"
        "(rdf/type pol-auth specir.onto/PolicyDoc)\n"
        "(rdf/type st-saved specir.onto/StateDoc)\n"
        "(rdf/type ent-order specir.onto/DomainEntityDoc)\n"
        "(rdf/type tbl-orders specir.onto/TableDoc)\n"
        "(rdf/type cap-save specir.onto/CapabilityDoc)\n"
        "(rdf/type pce-ui specir.onto/PieceDoc)\n"
        "(rdf/type pce-sldb specir.onto/PieceDoc)\n"
        "(s/triggers btn-save act-save)\n"
        "(s/invokes act-save api-save)\n"
        "(s/handled-by api-save hdl-save)\n"
        "(s/executes hdl-save op-save)\n"
        "(s/governed-by op-save pol-auth)\n"
        "(s/transitions op-save st-saved)\n"
        "(s/writes op-save ent-order)\n"
        "(s/persisted-in ent-order tbl-orders)\n"
        "(s/accepted-by cap-save test-save)\n"
        "(s/depends-on pce-ui pce-sldb)\n",
        encoding="utf-8",
    )

    client = KimunResidentClient(
        proj,
        kimun_bin=_kimun_bin(),
        env={"KIMUN_RESIDENT_DIR": str(rdir)},
    )
    try:
        chk = client.pkg_check()
        assert chk["ok"] is True
        assert chk["by-origin"]["locked"] == 2
        assert "specir/onto" in chk["order"]
        assert "specir/views" in chk["order"]

        rd = client.declare_read()
        contexts = {f["context"] for f in rd["files"]}
        assert {"specir.onto", "specir.views", "app.specir"} <= contexts

        chain = client.eval_expr(
            '(view-data {:query "[:find ?ctrl ?op ?tbl :where '
            '[?p1 :prop/r \\"specir.onto/triggers\\"] [?p1 :prop/a ?c] [?c :term/name ?ctrl] [?p1 :prop/b ?act] '
            '[?p2 :prop/r \\"specir.onto/invokes\\"] [?p2 :prop/a ?act] [?p2 :prop/b ?api] '
            '[?p3 :prop/r \\"specir.onto/handled-by\\"] [?p3 :prop/a ?api] [?p3 :prop/b ?hdl] '
            '[?p4 :prop/r \\"specir.onto/executes\\"] [?p4 :prop/a ?hdl] [?p4 :prop/b ?o] [?o :term/name ?op] '
            '[?p5 :prop/r \\"specir.onto/writes\\"] [?p5 :prop/a ?o] [?p5 :prop/b ?ent] '
            '[?p6 :prop/r \\"specir.onto/persisted-in\\"] [?p6 :prop/a ?ent] [?p6 :prop/b ?t] [?t :term/name ?tbl]]"})',
            memory=True,
            read_only=True,
        )
        assert chain["rows"] == [["btn-save", "op-save", "tbl-orders"]]

        vd = client.eval_expr('(view-data "capabilities")', memory=True, read_only=True)
        assert any(n["id"] == "cap-save" for n in vd["nodes"])
        assert any(n["id"] == "test-save" for n in vd["nodes"])

        hooks_out = client.eval_expr('(hooks)', memory=True, read_only=True)
        assert {h["name"] for h in hooks_out} >= {
            "action-invokes-api",
            "capability-has-test",
            "no-graph-ui-pron-dep",
        }
    finally:
        client.stop()
        shutil.rmtree(proj, ignore_errors=True)
        shutil.rmtree(rdir, ignore_errors=True)
