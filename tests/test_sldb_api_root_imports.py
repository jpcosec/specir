"""Los imports de sldb salen de la raíz de ``sldb.api``, sin submódulos (e8-145).

Ningún nombre se importa desde un submódulo de ``sldb.api`` salvo
``sldb.api.mcp``: submódulo público a propósito (import perezoso, extra ``mcp``).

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

# ``from sldb.api.<submódulo>[.<módulo>] import`` o ``import sldb.api.<submódulo>``.
_SUBMODULE_IMPORT = re.compile(
    r"(?:from\s+sldb\.api\.[a-z_][\w.]*\s+import\b|import\s+sldb\.api\.[a-z_][\w.]*)"
)


def _is_mcp(module: str) -> bool:
    return module == "sldb.api.mcp" or module.startswith("sldb.api.mcp.")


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
                    if node.module.startswith("sldb.api.") and not _is_mcp(node.module):
                        offenders.extend(
                            f"{py.relative_to(ROOT)}:{node.lineno}: "
                            f"from {node.module} import {alias.name} "
                            f"(debe ser from sldb.api import {alias.name})"
                            for alias in node.names
                        )
                elif isinstance(node, ast.Import):
                    offenders.extend(
                        f"{py.relative_to(ROOT)}:{node.lineno}: "
                        f"import {alias.name} (debe ser from sldb.api import ...)"
                        for alias in node.names
                        if alias.name.startswith("sldb.api.") and not _is_mcp(alias.name)
                    )
                elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                    offenders.extend(
                        f"{py.relative_to(ROOT)}:{node.lineno}: "
                        f"import desde submódulo en un string: {match.group(0)!r} "
                        f"(debe ser from sldb.api import ...)"
                        for match in _SUBMODULE_IMPORT.finditer(node.value)
                    )
    assert offenders == [], "\n".join(offenders)
