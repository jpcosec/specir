from __future__ import annotations
import json
import re
from specir.visual.exceptions import RenderError
from specir.visual.ir import ANY_STATE, SequenceIR, StateIR, ComponentIR, ActivityIR, DeploymentIR
from specir.visual.renderers.mermaid import ANY_STATE_ID

_UNSAFE_ID = re.compile(r"[^A-Za-z0-9_-]")


def _safe_segment(raw: str, taken: set[str]) -> str:
    base = _UNSAFE_ID.sub("_", str(raw)) or "node"
    candidate, num = base, 2
    while candidate in taken:
        candidate, num = f"{base}_{num}", num + 1
    taken.add(candidate)
    return candidate


def _kind_colors(style_kinds: dict) -> dict[str, dict[str, str]]:
    """Colores por kind desde `style.kinds`: las claves neutrales `fill`/`stroke` (las que usa
    mermaid, resueltas con la misma precedencia de sldb) y, encima, los overrides `plantuml`
    (`background`/`border`/`font`) si los hay. Sin claves ni overrides, el kind no sale."""
    colors: dict[str, dict[str, str]] = {}
    for kind, config in (style_kinds or {}).items():
        if not isinstance(config, dict):
            continue
        entry = _kind_entry(kind, config)
        if entry:
            colors[kind] = entry
    return colors


def _kind_entry(kind: str, config: dict) -> dict[str, str]:
    entry: dict[str, str] = {}
    neutral = {p: config[p] for p in ("fill", "stroke") if config.get(p)}
    if neutral:
        entry.update(_neutral_entry(kind, neutral))
    plantuml = config.get("plantuml")
    if isinstance(plantuml, dict):
        for src, dst in (("background", "fill"), ("border", "stroke"), ("font", "font-color")):
            value = plantuml.get(src)
            if isinstance(value, str) and value:
                entry[dst] = value
    return entry


def _neutral_entry(kind: str, neutral: dict) -> dict[str, str]:
    try:
        from specir.visual.notation_style import resolve_style
        resolved = resolve_style(None, kind, {kind: neutral}, None)
    except Exception:
        return {p: str(v) for p, v in neutral.items() if isinstance(v, str)}
    entry: dict[str, str] = {}
    for prop in ("fill", "stroke"):
        value = (resolved.get(prop) or {}).get("light")
        if value:
            entry[prop] = str(value)
    return entry



def _d2_activity_node_lines(step, ref: str) -> list[str]:
    out = []
    if step.kind in ("decision", "merge"):
        out.append(f'{ref}: "{step.label}"')
        out.append(f"{ref}.shape: diamond")
    elif step.kind in ("start", "end"):
        out.append(f'{ref}: "{step.label}"')
        out.append(f"{ref}.shape: circle")
    else:
        out.append(f'{ref}: "{step.label}"')
    if step.notes:
        out.append(f'{ref}__note: "{step.notes}"')
        out.append(f"{ref}__note.shape: page")
    return out


def _d2_activity_dest(ir, path: dict, target: str) -> str:
    # el fin es un paso: las flechas llegan a ese paso (antes quedaba suelto)
    if target in path:
        return path[target]
    return "__end" if target == ir.end else target


def _d2_activity_edge_lines(ir, path: dict) -> list[str]:
    lines = []
    for step in ir.steps:
        ref = path[step.id]
        if step.kind == "decision":
            for branch, target in step.branches.items():
                lines.append(f'{ref} -> {_d2_activity_dest(ir, path, target)}: "{branch}"')
        elif step.next:
            lines.append(f"{ref} -> {_d2_activity_dest(ir, path, step.next)}")
        if step.notes:
            lines.append(f"{ref} -- {ref}__note: {{style.stroke-dash: 3}}")
    return lines


def _d2_activity_own_steps(ir, by_id):
    start_step = by_id.get(ir.start) if ir.start else None
    end_step = by_id.get(ir.end) if ir.end else None
    # un paso `kind: start`/`kind: end` nombrado por start/end es el propio evento
    # (con su rotulo); si no, Start/End aparte, como en spec2viz
    own_start = start_step is not None and start_step.kind == "start"
    own_end = end_step is not None and end_step.kind == "end"
    return end_step, own_start, own_end


def _d2_activity_paths(ir):
    lanes = list(dict.fromkeys(s.partition for s in ir.steps if s.partition))
    lane_key = {lane: f"__lane{i}" for i, lane in enumerate(lanes)}
    path = {s.id: f"{lane_key[s.partition]}.{s.id}" if s.partition else s.id for s in ir.steps}
    return lanes, lane_key, path


def _d2_activity_header_lines(ir, own_start: bool, lanes, lane_key) -> list[str]:
    lines = ["direction: down"]
    if ir.start and not own_start:
        lines.append("__start: Start")
    for lane in lanes:
        lines.append(f'{lane_key[lane]}: "{lane}"')
    return lines


def _d2_activity_trailer_lines(ir, own_start: bool, own_end: bool, path: dict) -> list[str]:
    lines = []
    if ir.end and not own_end:
        lines.append("__end: End")
    if ir.start and not own_start:
        lines.append(f"__start -> {path.get(ir.start, ir.start)}")
    return lines


class D2Renderer:
    def render(self, ir) -> str:
        if isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            from specir.visual.renderers.view_d2 import view_to_d2

            return view_to_d2(ir)
        match ir:
            case SequenceIR():
                return self._sequence(ir)
            case StateIR():
                return self._state(ir)
            case ComponentIR():
                return self._component(ir)
            case ActivityIR():
                return self._activity(ir)
            case DeploymentIR():
                return self._deployment(ir)
            case _:
                raise RenderError(f"D2Renderer cannot render {type(ir).__name__}")

    def _sequence(self, ir: SequenceIR) -> str:
        lines = ["direction: right"]
        for p in ir.participants:
            lines.append(f"{p.id}: {p.id}")
        for msg in ir.messages:
            lines.append(f"{msg.from_} -> {msg.to}: {msg.message}")
        return "\n".join(lines)

    def _state(self, ir: StateIR) -> str:
        lines = ["direction: right"]
        # una transicion sin estado de origen (ANY_STATE) sale de un pseudoestado `*` punteado
        if any(t.from_ == ANY_STATE for t in ir.transitions):
            lines.append(f'{ANY_STATE_ID}: "{ANY_STATE}" {{style.stroke-dash: 3}}')
        for t in ir.transitions:
            label = t.event or ""
            if t.cond:
                label += f" [{t.cond}]" if label else f"[{t.cond}]"
            source = ANY_STATE_ID if t.from_ == ANY_STATE else t.from_
            lines.append(f"{source} -> {t.to}: {label}")
        return "\n".join(lines)

    def _component(self, ir: ComponentIR) -> str:
        lines = ["direction: right"]
        node_map = {node.id: node for node in ir.nodes}
        # ids seguros para D2 (un `.` en el id crearia un nivel falso): se desambiguan y el
        # rotulo conserva el texto original
        taken: set[str] = set()
        safe_ids = {node.id: _safe_segment(node.id, taken) for node in ir.nodes}
        contained = {child for node in ir.nodes for child in node.contains if child in node_map}
        kind_colors = _kind_colors(ir.style_kinds)
        path: dict[str, str] = {}
        emitted: set[str] = set()

        def emit(node, prefix: str) -> None:
            if node.id in emitted:
                return
            emitted.add(node.id)
            ref = f"{prefix}{safe_ids[node.id]}"
            path[node.id] = ref
            lines.append(f"{ref}: {json.dumps(node.label or node.id, ensure_ascii=False)}")
            for prop, color in kind_colors.get(node.kind, {}).items():
                lines.append(f"{ref}.style.{prop}: {json.dumps(color, ensure_ascii=False)}")
            for child_id in node.contains:
                child = node_map.get(child_id)
                if child is not None:
                    emit(child, f"{ref}.")
                else:
                    # miembro sin nodo propio: se declara dentro, una sola vez, con su ruta
                    seg = _safe_segment(child_id, taken)
                    path.setdefault(child_id, f"{ref}.{seg}")
                    lines.append(f"{ref}.{seg}: {json.dumps(str(child_id), ensure_ascii=False)}")

        for node in ir.nodes:
            if node.id not in contained:
                emit(node, "")
        for node in ir.nodes:  # huerfanos de un ciclo de `contains`
            emit(node, "")
        for edge in ir.edges:
            label = edge.label or edge.relation
            src, dst = path.get(edge.from_, safe_ids.get(edge.from_, edge.from_)), path.get(edge.to, safe_ids.get(edge.to, edge.to))
            lines.append(f"{src} -> {dst}: {json.dumps(label, ensure_ascii=False)}")
        return "\n".join(lines)

    def _activity(self, ir: ActivityIR) -> str:
        by_id = {step.id: step for step in ir.steps}
        end_step, own_start, own_end = _d2_activity_own_steps(ir, by_id)
        lanes, lane_key, path = _d2_activity_paths(ir)
        lines = _d2_activity_header_lines(ir, own_start, lanes, lane_key)
        for step in ir.steps:
            lines.extend(_d2_activity_node_lines(step, path[step.id]))
        lines.extend(_d2_activity_trailer_lines(ir, own_start, own_end, path))
        lines.extend(_d2_activity_edge_lines(ir, path))
        if end_step is not None and not own_end:
            lines.append(f"{path[end_step.id]} -> __end")
        return "\n".join(lines)

    def _deployment(self, ir: DeploymentIR) -> str:
        lines = ["direction: right"]
        art_map = {a.id: a for a in ir.artifacts}
        node_map = {n.id: n for n in ir.nodes}
        nested = {ref for n in ir.nodes for ref in n.contains if ref in node_map}
        # cada elemento se nombra por su ruta de contenedores (`vpc.subnet.cluster`): las aristas
        # tienen que usar esa ruta, si no d2 crea un elemento suelto con el mismo id
        path: dict[str, str] = {}

        def emit(node, prefix: str) -> None:
            ref_path = f"{prefix}{node.id}"
            path[node.id] = ref_path
            lines.append(f"{ref_path}: \"{node.label}\"")
            for ref in node.contains:
                if ref in art_map:
                    path.setdefault(ref, f"{ref_path}.{ref}")
                    lines.append(f"{ref_path}.{ref}: \"{art_map[ref].label}\"")
                elif ref in node_map:
                    emit(node_map[ref], f"{ref_path}.")

        for node in ir.nodes:
            if node.id not in nested:
                emit(node, "")
        for conn in ir.connections:
            src, dst = path.get(conn.from_, conn.from_), path.get(conn.to, conn.to)
            dashed = " {style.stroke-dash: 3}" if conn.kind in ("deploy", "manifest") else ""
            label = conn.text
            if label:
                lines.append(f"{src} -> {dst}: \"{label}\"{dashed}")
            elif dashed:
                lines.append(f"{src} -> {dst}:{dashed}")
            else:
                lines.append(f"{src} -> {dst}")
        return "\n".join(lines)
