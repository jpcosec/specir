"""specIR as a package of sldb: the `sldb.plugins` entry point `specir.plugin:PLUGIN`.

`PLUGIN` carries specIR's `PackageDeclaration` (`specir.install.package_declaration`, the
same one `specir install` installs through `sldb.api.install_package`) and its MCP
extension, so `sldb stores install-package specir` installs the package by name and
`sldb mcp` discovers `specir.mcp_extension:register` without `--extension`
(sldb's `docs/architecture/packages.md`).

The MCP callable is a lazy wrapper: loading this module for an install must not pull
`sldb.api.mcp` (the `mcp` extra) into an environment that only installs packages.
"""

from __future__ import annotations

from typing import Any

from specir.install import package_declaration

__all__ = ["PLUGIN", "package_declaration", "register_mcp"]


def register_mcp(server: Any, context: Any) -> None:
    """Register specIR's MCP tools on a server of `sldb mcp`, importing the extension on use."""
    from specir.mcp_extension import register

    register(server, context)


#: The plugin sldb discovers by the `sldb.plugins` entry point named `specir`.
PLUGIN: dict[str, Any] = {"declaration": package_declaration, "mcp_extension": register_mcp}
