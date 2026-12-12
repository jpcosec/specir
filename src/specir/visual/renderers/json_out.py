"""JSON output (`json` renderer, `.artifact.json`), migrated from `spec2viz.renderers.JsonRenderer`."""

from __future__ import annotations

import dataclasses


class JsonRenderer:
    def render(self, ir):
        if isinstance(ir, dict):
            return ir
        if hasattr(ir, "model_dump"):
            return ir.model_dump()
        if dataclasses.is_dataclass(ir):
            # las IR de specir son dataclasses (StateIR, ...): sin esto el resultado no era un
            # dict serializable y `render_to_file` reventaba concatenandolo como texto con la
            # cabecera de procedencia (TypeError).
            return dataclasses.asdict(ir)
        return ir


__all__ = ["JsonRenderer"]
