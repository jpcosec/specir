"""Toda invocación de mmdc desde specIR lleva `-p` con un puppeteer config sin GPU.

Sin ese config, Chrome headless de puppeteer puede atascarse en la GPU
(procesos gpu-process en estado D sobre /dev/dri/renderD128); hoy cada agente
lo esquiva exportando variables de entorno a mano. La prueba mockea el
subprocess: no necesita mmdc instalado y lee el config en el momento de la
llamada, antes de que el TemporaryDirectory se borre.
"""

from __future__ import annotations

import importlib
import json
from pathlib import Path

# `specir.visual.__init__` re-exporta la función `lint_mermaid` con el mismo
# nombre que el submódulo; `import ... as` ligaría la función, no el módulo.
lm = importlib.import_module("specir.visual.lint_mermaid")


class _Completed:
    returncode = 0
    stdout = ""
    stderr = ""


def _capture(monkeypatch):
    seen: dict = {}

    def fake_run(cmd, **kwargs):
        seen["cmd"] = [str(c) for c in cmd]
        out = Path(cmd[cmd.index("-o") + 1])
        out.write_text("<svg/>", encoding="utf-8")
        if "-p" in cmd:
            seen["puppeteer"] = json.loads(
                Path(cmd[cmd.index("-p") + 1]).read_text(encoding="utf-8")
            )
        return _Completed()

    monkeypatch.setattr(lm, "mmdc_path", lambda: "mmdc-fake")
    monkeypatch.setattr(lm.subprocess, "run", fake_run)
    return seen


def test_mmdc_call_passes_no_gpu_puppeteer_config(monkeypatch):
    seen = _capture(monkeypatch)

    assert lm.lint_mermaid("graph TD\n    a --> b\n") == []

    cmd = seen["cmd"]
    assert cmd[0] == "mmdc-fake"
    assert "-p" in cmd, f"mmdc invoked without puppeteer config: {cmd}"
    args = seen["puppeteer"]["args"]
    assert "--disable-gpu" in args
    assert "--use-angle=swiftshader" in args
    assert "--no-sandbox" in args


def test_assert_mermaid_ok_also_passes_no_gpu_config(monkeypatch):
    seen = _capture(monkeypatch)

    lm.assert_mermaid_ok("graph TD\n    a --> b\n", source="x.mmd")

    assert "-p" in seen["cmd"]
    assert "--disable-gpu" in seen["puppeteer"]["args"]
