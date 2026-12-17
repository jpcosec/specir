"""The suite of kimun-plugin-specir, specIR's own plugin in its own repository, run from here.

deskops only takes a `.py` under this repository's `tests/` as test evidence, so a task whose
code lives in the plugin closes with this file. It skips where the plugin or kimun is not
checked out (specIR's CI has neither); a kimun that is there but broken fails the test.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

PROJECTS = Path(__file__).resolve().parents[3]
PLUGIN = PROJECTS / "kimun-plugins" / "kimun-plugin-specir"


def test_the_suite_of_the_kimun_plugin_passes() -> None:
    run_foreign_suite = pytest.importorskip("deskops.testing.foreign_suites").run_foreign_suite
    kimun = Path(os.environ.get("KIMUN_BIN") or PROJECTS / "kimun" / "bin" / "kimun")
    for needed in (PLUGIN, kimun):
        if not needed.exists():
            pytest.skip(f"not checked out here: {needed}")
    run_foreign_suite(
        [sys.executable, "-m", "pytest", "-q", "tests/test_plugin.py"],
        cwd=PLUGIN,
        env={**os.environ, "KIMUN_BIN": str(kimun)},
    )
