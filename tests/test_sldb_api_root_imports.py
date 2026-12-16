"""Los imports de sldb salen de la raíz de ``sldb.api``, sin submódulos (e8-145).

Ningún nombre se importa desde un submódulo de ``sldb.api`` salvo
``sldb.api.mcp``: submódulo público a propósito (import perezoso, extra ``mcp``).
Tampoco se importa ningún otro módulo de sldb (``sldb.mcp``, ``sldb.models``,
``sldb.notations``, ``sldb.code``, ...): solo ``sldb.api`` y ``sldb.api.mcp``.

La raíz de sldb (``origin/main``, ``3bad011f5``) exporta todos los nombres que
specIR usa, con el mismo nombre salvo seis renombrados: ``ValidationError`` ->
``NotationValidationError``, ``SHAPES`` -> ``NOTATION_SHAPES``, ``MODEL_REFS`` ->
``NOTATION_MODEL_REFS``, ``contrast`` -> ``wcag_contrast``, ``node_id`` ->
``projection_node_id`` y ``find_store`` -> ``find_spec_store``. Por eso ya no
hay allowlist: todo sale de ``from sldb.api import X``.

Adaptado de graph_ui ``tests/test_sldb_api_root_imports.py``. También cuentan
los imports dentro de strings de código.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Un import de sldb dentro de un string de código.
_IMPORT_IN_STRING = re.compile(
    r"(?:from\s+(sldb(?:\.[a-z_][\w.]*)?)\s+import\b|import\s+(sldb(?:\.[a-z_][\w.]*)?)\b)"
)


def _is_mcp(module: str) -> bool:
    return module == "sldb.api.mcp" or module.startswith("sldb.api.mcp.")


def _is_public(module: str) -> bool:
    """``sldb.api`` y su puerta de extensión MCP; ningún otro submódulo de sldb."""
    return module == "sldb.api" or _is_mcp(module)


def test_root_names_are_not_imported_from_sldb_api_submodules():
    offenders = []
    for area in ("src", "frontends", "tests"):
        base = ROOT / area
        if not base.exists():
            continue
        for py in sorted(base.rglob("*.py")):
            if py == Path(__file__).resolve():
                continue
            for node in ast.walk(ast.parse(py.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and node.module:
                    if node.module == "sldb":
                        offenders.extend(
                            f"{py.relative_to(ROOT)}:{node.lineno}: "
                            f"from sldb import {alias.name} "
                            f"(debe ser from sldb.api import {alias.name})"
                            for alias in node.names
                            if alias.name != "api"
                        )
                    elif node.module.startswith("sldb.") and not _is_public(node.module):
                        offenders.extend(
                            f"{py.relative_to(ROOT)}:{node.lineno}: "
                            f"from {node.module} import {alias.name} "
                            f"(debe ser from sldb.api import {alias.name}; "
                            f"sldb.api.mcp es la puerta de la extensión MCP)"
                            for alias in node.names
                        )
                elif isinstance(node, ast.Import):
                    offenders.extend(
                        f"{py.relative_to(ROOT)}:{node.lineno}: "
                        f"import {alias.name} (debe ser from sldb.api import ...; "
                        f"sldb.api.mcp es la puerta de la extensión MCP)"
                        for alias in node.names
                        if alias.name.startswith("sldb.") and not _is_public(alias.name)
                    )
                elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                    for match in _IMPORT_IN_STRING.finditer(node.value):
                        module = match.group(1) or match.group(2)
                        if module.startswith("sldb.") and not _is_public(module):
                            offenders.append(
                                f"{py.relative_to(ROOT)}:{node.lineno}: "
                                f"import de sldb fuera de sldb.api en un string: {match.group(0)!r} "
                                f"(debe ser from sldb.api import ...; sldb.api.mcp es la puerta de la extensión MCP)"
                            )
    assert offenders == [], "\n".join(offenders)
