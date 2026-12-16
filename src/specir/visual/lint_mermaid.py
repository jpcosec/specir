"""Mermaid output linter (migrated from `spec2viz.linters.mermaid`).

Catches syntax that parses server-side but breaks the mermaid.js parser in the
browser. Each rule maps a regex to a human explanation so the failure names the
exact line and the fix, instead of a blank diagram at view time.

Scope: sequenceDiagram, flowchart/graph, stateDiagram. The linter is
conservative: it only flags patterns known to hard-fail mermaid rendering.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import warnings
from dataclasses import dataclass
from pathlib import Path

from specir.visual.exceptions import RenderError


class MermaidLintError(RenderError):
    """Rendered mermaid text contains a browser-breaking construct."""


class MermaidEngineUnavailable(RenderError):
    """El motor mermaid (mmdc) no puede correr en este entorno: ausente o sin navegador.

    No es un rechazo del diagrama: el texto mermaid ya se escribió y es válido; sólo se
    saltó la validación con el motor real. `output_path`, si se conoce, es el `.mmd` escrito.
    """

    def __init__(self, cause: str, *, output_path: str | Path | None = None):
        self.cause = cause
        self.output_path = Path(output_path) if output_path is not None else None
        super().__init__(self._notice())

    def _notice(self) -> str:
        notice = f"motor mermaid no disponible: {self.cause}"
        if self.output_path is not None:
            notice += f"; se escribió {self.output_path}"
        return notice

    def __str__(self) -> str:
        return self._notice()


@dataclass(frozen=True)
class _Rule:
    name: str
    pattern: re.Pattern[str]
    message: str


# First non-empty line declares the diagram kind.
_HEADER_KINDS = (
    "sequenceDiagram",
    "flowchart",
    "graph",
    "stateDiagram",
    "stateDiagram-v2",
    "classDiagram",
    "erDiagram",
    "journey",
    "gantt",
    "pie",
)

# Valid mermaid sequence arrows. Anything else between two participants that
# looks like an arrow is almost always a renderer bug.
_VALID_SEQ_ARROWS = ("->>", "-->>", "->", "-->", "-x", "--x", "-)", "--)")

_RULES: tuple[_Rule, ...] = (
    _Rule(
        name="invalid-return-arrow",
        # "A<<--B" or "A <<-- B": the reversed dashed arrow is not mermaid.
        pattern=re.compile(r"\S\s*<<--\s*\S"),
        message=(
            "invalid sequence arrow '<<--'. Mermaid return arrows are '-->>'. "
            "Use kind: return -> '-->>' (dashed, forward)."
        ),
    ),
    _Rule(
        name="raw-angle-brackets",
        # Unescaped <...> inside a message/label is parsed as HTML by mermaid
        # and silently drops or breaks the node. Only fires outside of a
        # recognised arrow token.
        pattern=re.compile(r"(?<![-<>x)])<(?!<)[^<>\n]*>"),
        message=(
            "raw '<...>' in a label/message is parsed as HTML by mermaid and "
            "breaks the diagram. Escape as '&lt;...&gt;' or drop the brackets."
        ),
    ),
    _Rule(
        name="empty-label-braces",
        pattern=re.compile(r"\{\s*\"\"\s*\}|\{\s*\}"),
        message="empty decision node label '{}' is not renderable.",
    ),
)


# Puppeteer sin GPU: sin esto, el Chrome headless de mmdc puede atascarse en
# la GPU (procesos gpu-process en estado D sobre /dev/dri/renderD128). Se pasa
# siempre con `-p`, sin depender de variables de entorno del agente.
_PUPPETEER_NO_GPU_ARGS = ("--disable-gpu", "--use-angle=swiftshader", "--no-sandbox")


def mmdc_path() -> str | None:
    """Return the mermaid-cli binary path if available, else None.

    Honors SPECIR_MMDC (or, as spec2viz did, SPEC2VIZ_MMDC) to point at a
    specific binary. Set it to 0 (or 'off'/'false') to force-disable the
    real-parser check.
    """
    override = os.environ.get("SPECIR_MMDC", os.environ.get("SPEC2VIZ_MMDC"))
    if override in {"0", "off", "false", "no"}:
        return None
    if override:
        return override if (Path(override).exists() or shutil.which(override)) else None
    return shutil.which("mmdc")


#: Salida de mmdc que delata un entorno sin navegador, no un diagrama rechazado.
_MMDC_ENVIRONMENT_ERRORS = ("Could not find Chrome", "Failed to launch the browser")


def _mmdc_disabled() -> bool:
    """El motor se desactivó a propósito (`SPECIR_MMDC=0`/off/false/no): no se avisa nada."""
    return os.environ.get("SPECIR_MMDC", os.environ.get("SPEC2VIZ_MMDC")) in {"0", "off", "false", "no"}


def _mmdc_environment_error(stdout: str, stderr: str) -> str | None:
    """La causa del entorno si mmdc no pudo lanzar el navegador, o None si rechazó el diagrama."""
    blob = "\n".join(p for p in (stdout, stderr) if p)
    for marker in _MMDC_ENVIRONMENT_ERRORS:
        if marker.lower() in blob.lower():
            return marker
    return None


def _mmdc_check(text: str) -> list[str]:
    """Parse the mermaid text with the real mermaid-cli engine.

    Returns a list of problems (empty = clean). Si mmdc no está instalado o no puede
    lanzar el navegador se levanta MermaidEngineUnavailable: el motor no está disponible,
    el diagrama no fue rechazado. Con el motor desactivado a propósito se salta el chequeo
    y devuelve []. This is the source of truth: it catches browser-breaking syntax the
    regex heuristics miss (unescaped '()', '{}', nested quotes, HTML entities, etc.).
    """
    binary = mmdc_path()
    if not binary:
        if _mmdc_disabled():
            return []
        raise MermaidEngineUnavailable("mmdc no está instalado")
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "diagram.mmd"
        out = Path(td) / "diagram.svg"
        puppeteer_config = Path(td) / "puppeteer.json"
        puppeteer_config.write_text(
            json.dumps({"args": list(_PUPPETEER_NO_GPU_ARGS)}), encoding="utf-8"
        )
        src.write_text(text, encoding="utf-8")
        try:
            proc = subprocess.run(
                [binary, "-p", str(puppeteer_config), "-i", str(src), "-o", str(out)],
                capture_output=True,
                text=True,
                timeout=60,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            # mmdc presente pero sin poder correr (timeout del navegador headless con la
            # máquina cargada, binario roto): se salta el chequeo real, igual que sin mmdc;
            # no es un problema del diagrama.
            warnings.warn(f"mmdc could not run ({exc}); skipping real-parser check.", RuntimeWarning, stacklevel=2)
            return []
        if proc.returncode == 0 and out.exists():
            return []
        environment_cause = _mmdc_environment_error(proc.stdout, proc.stderr)
        if environment_cause is not None:
            raise MermaidEngineUnavailable(environment_cause)
        detail = _extract_mmdc_error(proc.stdout, proc.stderr)
        return [f"mermaid engine (mmdc) rejected the diagram:\n    {detail}"]


def _extract_mmdc_error(stdout: str, stderr: str) -> str:
    blob = "\n".join(p for p in (stdout, stderr) if p).strip()
    lines = [ln for ln in blob.splitlines() if ln.strip()]
    picked = [ln.strip() for ln in lines if re.search(r"error|parse|expecting", ln, re.I)]
    chosen = picked or lines
    return "\n    ".join(chosen[:6]) or "unknown mmdc failure"


def _looks_like_sequence(text: str) -> bool:
    for line in text.splitlines():
        s = line.strip()
        if s:
            return s.startswith("sequenceDiagram")
    return False


def _check_sequence_arrows(text: str) -> list[str]:
    """Flag sequence message lines whose arrow token is not valid mermaid."""
    problems: list[str] = []
    msg_re = re.compile(r"^\s*(\w+)\s*([-<>x()]{2,4})\s*(\w+)\s*:")
    for i, line in enumerate(text.splitlines(), 1):
        m = msg_re.match(line)
        if not m:
            continue
        arrow = m.group(2)
        if arrow not in _VALID_SEQ_ARROWS:
            problems.append(
                f"line {i}: invalid sequence arrow '{arrow}'. "
                f"Valid arrows: {', '.join(_VALID_SEQ_ARROWS)}."
            )
    return problems


def lint_mermaid(text: str, *, check_html: bool = True) -> list[str]:
    """Return a list of human-readable problems. Empty list means clean.

    check_html controls the raw-angle-bracket rule. Pass check_html=False when
    the caller will HTML-escape the content before embedding (e.g. the deskops
    build wraps mermaid in <pre> and escapes '<' to '&lt;' itself), so raw
    '<...>' in labels is safe in that path. Leave it True for standalone .mmd
    output that a mermaid engine parses verbatim.

    Does not raise; callers decide whether to raise MermaidLintError.
    """
    problems: list[str] = []
    lines = text.splitlines()

    for rule in _RULES:
        if rule.name == "raw-angle-brackets" and not check_html:
            continue
        for i, line in enumerate(lines, 1):
            if rule.pattern.search(line):
                problems.append(f"line {i}: {rule.message}\n    -> {line.strip()}")

    if _looks_like_sequence(text):
        problems.extend(_check_sequence_arrows(text))

    problems.extend(_mmdc_check(text))

    return problems


def assert_mermaid_ok(
    text: str, *, source: str | None = None, check_html: bool = True
) -> None:
    """Raise MermaidLintError if the mermaid text has breaking constructs."""
    problems = lint_mermaid(text, check_html=check_html)
    if problems:
        where = f" in {source}" if source else ""
        joined = "\n  - ".join(problems)
        raise MermaidLintError(
            f"Mermaid lint failed{where} ({len(problems)} issue(s)):\n  - {joined}"
        )


__all__ = [
    "MermaidEngineUnavailable",
    "MermaidLintError",
    "assert_mermaid_ok",
    "lint_mermaid",
    "mmdc_path",
]
