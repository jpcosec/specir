from __future__ import annotations
import re
from dataclasses import dataclass, replace
from specir.visual.exceptions import RenderError
from specir.visual.ir import ANY_STATE, ClassIR, SequenceIR, StateIR, ComponentIR, ActivityIR, DeploymentIR
from specir.visual.renderers.class_diagram import render_plantuml_class
from specir.visual.renderers.mermaid import ANY_STATE_ID

_UNSAFE_ID = re.compile(r"[^A-Za-z0-9_]")


@dataclass(frozen=True)
class _EmitStepsParams:
    """El contexto que la emisión de pasos de actividad pasa entre ramas."""

    lines: list
    step_map: dict
    end: str | None
    visited: set
    lane: list | None = None


def _safe_ids(raw_ids) -> dict[str, str]:
    """Alias PlantUML validos: un id con `-`/`.` rompe el alias (`as ZONA-afuera`); se sustituye
    lo no seguro por `_` y se desambigua con sufijo numerico (el rotulo conserva el original)."""
    mapping: dict[str, str] = {}
    taken: set[str] = set()
    for raw in raw_ids:
        if raw in mapping:
            continue
        base = _UNSAFE_ID.sub("_", str(raw)) or "node"
        candidate, num = base, 2
        while candidate in taken:
            candidate, num = f"{base}_{num}", num + 1
        taken.add(candidate)
        mapping[raw] = candidate
    return mapping


_PARTICIPANT_KW = {"actor": "actor", "boundary": "boundary", "database": "database"}
_ARROW = {"sync": "->", "async": "->>", "return": "<--"}
_NODE_KW = {"database": "database"}
_DEFAULT_COMPONENT_KIND_STYLES = {
    "core": {"background": "#D8ECFF", "border": "#4C78A8", "font": "#16324F"},
    "boundary": {"background": "#FCECC9", "border": "#D4A73C", "font": "#5E450B"},
    "database": {"background": "#DCEFD8", "border": "#5A9B5A", "font": "#1F4F1F"},
}


def _emit_plantuml_state(s, indent: str, lines, state_map, initial) -> None:
    label = str(s.label or s.id).replace('"', "'")
    if not s.contains:
        if indent:
            lines.append(f'{indent}state "{label}" as {s.id}')
        return
    lines.append(f'{indent}state "{label}" as {s.id} {{')
    for child_id in s.contains:
        child = state_map.get(child_id)
        if child is None:
            lines.append(f"{indent}  state {child_id}")
        else:
            _emit_plantuml_state(child, indent + "  ", lines, state_map, initial)
    for child_id in s.contains:
        child = state_map.get(child_id)
        if child is not None and (child.initial or child_id == initial):
            lines.append(f"{indent}  [*] --> {child_id}")
    lines.append(f"{indent}}}")


def _plantuml_state_transitions(ir) -> list[str]:
    lines = []
    for t in ir.transitions:
        source = ANY_STATE_ID if t.from_ == ANY_STATE else t.from_
        label = t.event or ""
        if t.cond:
            label += f" [{t.cond}]" if label else f"[{t.cond}]"
        if t.action:
            label += f" / {t.action}" if label else f"/ {t.action}"
        lines.append(f"{source} --> {t.to} : {label}" if label else f"{source} --> {t.to}")
    return lines


def _neutral_kind_style(kind: str, neutral: dict) -> dict[str, str]:
    # claves neutrales `fill`/`stroke` (las que usa mermaid), resueltas con la misma
    # precedencia de sldb: fill -> fondo, stroke -> borde. Sin esto, un kind que solo
    # trae neutrales (o que no esta en los defaults) salia gris en el PNG/SVG.
    try:
        from specir.visual.notation_style import resolve_style
        resolved = resolve_style(None, kind, {kind: neutral}, None)
    except Exception:
        entry = {}
        if isinstance(neutral.get("fill"), str):
            entry["background"] = neutral["fill"]
        if isinstance(neutral.get("stroke"), str):
            entry["border"] = neutral["stroke"]
        return entry
    entry = {}
    for prop, key in (("fill", "background"), ("stroke", "border")):
        value = (resolved.get(prop) or {}).get("light")
        if value:
            entry[key] = str(value)
    return entry


def _merged_kind_style(kind: str, config: dict, base: dict) -> dict[str, str]:
    merged = dict(base)
    neutral = {p: config[p] for p in ("fill", "stroke") if config.get(p)}
    if neutral:
        merged.update(_neutral_kind_style(kind, neutral))
    plantuml = config.get("plantuml")
    if isinstance(plantuml, dict):
        for key in ("background", "border", "font"):
            value = plantuml.get(key)
            if isinstance(value, str) and value:
                merged[key] = value
    return merged


def _plantuml_top_initial(ir, contained) -> str:
    return ir.initial if ir.initial and ir.initial not in contained else next((s.id for s in ir.states if s.id not in contained and s.initial), "")


class PlantUMLRenderer:
    def render(self, ir) -> str:
        if isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            from specir.visual.renderers.view_plantuml import view_to_plantuml

            return view_to_plantuml(ir)
        handlers = {
            ClassIR: render_plantuml_class,
            SequenceIR: self._sequence,
            StateIR: self._state,
            ComponentIR: self._component,
            ActivityIR: self._activity,
            DeploymentIR: self._deployment,
        }
        for model, handler in handlers.items():
            if isinstance(ir, model):
                return handler(ir)
        raise RenderError(f"PlantUMLRenderer cannot render {type(ir).__name__}")

    def _sequence(self, ir: SequenceIR) -> str:
        lines = ["@startuml"]
        for p in ir.participants:
            lines.append(f"{_PARTICIPANT_KW.get(p.kind, 'participant')} {p.id}")
        lines.append("")
        # Consecutive messages sharing a group render as one group block.
        current = None
        for msg in ir.messages:
            if msg.group != current:
                if current is not None:
                    lines.append("end")
                if msg.group is not None:
                    lines.append(f"group {msg.group}")
                current = msg.group
            arrow = _ARROW.get(msg.kind, "->")
            line = f"{msg.from_} {arrow} {msg.to}: {msg.message}"
            if msg.condition:
                line += f"  [{msg.condition}]"
            lines.append(line)
        if current is not None:
            lines.append("end")
        lines.append("@enduml")
        return "\n".join(lines)

    def _state(self, ir: StateIR) -> str:
        lines = ["@startuml"]
        # una transicion sin estado de origen (ANY_STATE) sale de un pseudoestado `*` punteado
        if any(t.from_ == ANY_STATE for t in ir.transitions):
            lines.append(f'state "{ANY_STATE}" as {ANY_STATE_ID} ##[dashed]')
        # compuestos: bloque anidado con sus hijos (y su inicial interna, si la hay);
        # las hojas de primer nivel no se declaran, como hasta ahora (las crean las transiciones).
        state_map = {s.id: s for s in ir.states}
        contained = {c for s in ir.states for c in (s.contains or [])}
        for s in ir.states:
            if s.id not in contained and s.contains:
                _emit_plantuml_state(s, "", lines, state_map, ir.initial)
        top_initial = _plantuml_top_initial(ir, contained)
        if top_initial:
            lines.append(f"[*] --> {top_initial}")
        lines.append("")
        lines.extend(_plantuml_state_transitions(ir))
        lines.append("@enduml")
        return "\n".join(lines)

    def _component(self, ir: ComponentIR) -> str:
        lines = ["@startuml"]
        style_kinds = self._resolve_component_kind_styles(ir)
        if style_kinds:
            lines.extend(self._emit_component_kind_styles(style_kinds))
            lines.append("")
        node_map = {node.id: node for node in ir.nodes}
        safe_ids = _safe_ids([node.id for node in ir.nodes])
        contained = {
            child_id
            for node in ir.nodes
            for child_id in node.contains
            if child_id in node_map
        }
        for node in ir.nodes:
            if node.id in contained:
                continue
            self._emit_component_node(lines, node, node_map, indent="", safe_ids=safe_ids)
        lines.append("")
        for edge in ir.edges:
            src = safe_ids.get(edge.from_, edge.from_)
            dst = safe_ids.get(edge.to, edge.to)
            lines.append(f"{src} --> {dst} : {edge.label or edge.relation}")
        lines.append("@enduml")
        return "\n".join(lines)

    def _emit_component_node(
        self,
        lines: list[str],
        node,
        node_map: dict[str, object],
        indent: str,
        safe_ids: dict[str, str] | None = None,
    ) -> None:
        safe_ids = safe_ids if safe_ids is not None else _safe_ids([n.id for n in node_map.values()])
        alias = safe_ids.get(node.id, node.id)
        if node.contains:
            lines.append(
                f'{indent}package "{node.label}" as {alias} <<{node.kind}>> {{'
            )
            for child_id in node.contains:
                child = node_map.get(child_id)
                if child is None:
                    lines.append(f"{indent}  [{child_id}]")
                    continue
                self._emit_component_node(lines, child, node_map, indent=f"{indent}  ", safe_ids=safe_ids)
            lines.append(f"{indent}}}")
            return

        kw = self._component_keyword(node.kind)
        lines.append(f'{indent}{kw} "{node.label}" as {alias} <<{node.kind}>>')

    def _component_keyword(self, kind: str) -> str:
        if kind == "boundary":
            return "rectangle"
        if kind == "database":
            return "database"
        return "component"

    def _resolve_component_kind_styles(
        self, ir: ComponentIR
    ) -> dict[str, dict[str, str]]:
        styles = {
            kind: dict(values)
            for kind, values in _DEFAULT_COMPONENT_KIND_STYLES.items()
        }
        for kind, config in ir.style_kinds.items():
            if not isinstance(config, dict):
                continue
            merged = _merged_kind_style(kind, config, styles.get(kind, {}))
            if merged:
                styles[kind] = merged
        used_kinds = {node.kind for node in ir.nodes}
        return {kind: styles[kind] for kind in used_kinds if kind in styles}

    def _emit_component_kind_styles(
        self, styles: dict[str, dict[str, str]]
    ) -> list[str]:
        lines: list[str] = []
        for kind, values in sorted(styles.items()):
            background = values.get("background")
            border = values.get("border")
            font = values.get("font")
            for shape in ("component", "rectangle", "database", "package"):
                if background:
                    lines.append(
                        f"skinparam {shape}<<{kind}>> BackgroundColor {background}"
                    )
                if border:
                    lines.append(f"skinparam {shape}<<{kind}>> BorderColor {border}")
                if font:
                    lines.append(f"skinparam {shape}<<{kind}>> FontColor {font}")
        return lines

    def _activity(self, ir: ActivityIR) -> str:
        lines = ["@startuml"]
        step_map = {s.id: s for s in ir.steps}
        # con particiones, PlantUML necesita el primer carril antes de `start`
        first = step_map.get(ir.start)
        lane = [first.partition if first is not None and any(s.partition for s in ir.steps) else None]
        if lane[0]:
            lines.append(f"|{lane[0]}|")
        # sin `start` (un lazo) no hay nodo inicial: se recorren los pasos desde el
        # primero y `visited` corta el retorno; `stop` solo si hay `end`
        entry = ir.start or (ir.steps[0].id if ir.steps else None)
        if ir.start:
            lines.append("start")
        self._emit_steps(entry, _EmitStepsParams(lines, step_map, ir.end, set(), lane))
        if ir.end:
            lines.append("stop")
        lines.append("@enduml")
        return "\n".join(lines)

    def _emit_steps(self, current, params: _EmitStepsParams):
        lines, step_map, end, visited = params.lines, params.step_map, params.end, params.visited
        lane = params.lane if params.lane is not None else [None]
        if params.lane is None:
            params = replace(params, lane=lane)
        while current and current != end and current not in visited:
            visited.add(current)
            step = step_map.get(current)
            if step is None:
                break
            if step.partition and step.partition != lane[0]:
                lines.append(f"|{step.partition}|")
                lane[0] = step.partition
            if step.kind == "merge":
                # el `endif` de PlantUML ya une las ramas: el merge no dibuja nada propio
                current = step.next
                continue
            if step.kind == "start":
                # el paso `kind: start` es el propio `start` de PlantUML: no se dibuja
                # como accion aparte (el `kind: end` ya corta el recorrido en `stop`)
                if step.notes:
                    lines.append(f"note right: {step.notes}")
                current = step.next
                continue
            if step.kind == "decision":
                lines.append(f"if ({step.label}?) then (yes)")
                yes = step.branches.get("yes")
                self._emit_steps(yes, replace(params, visited=set(visited)))
                lines.append("else (no)")
                no = step.branches.get("no")
                self._emit_steps(no, replace(params, visited=set(visited)))
                lines.append("endif")
                return
            else:
                lines.append(f":{step.label};")
                if step.notes:
                    lines.append(f"note right: {step.notes}")
                current = step.next

    def _deployment(self, ir: DeploymentIR) -> str:
        art_map = {a.id: a for a in ir.artifacts}
        node_map = {n.id: n for n in ir.nodes}
        nested = {ref for n in ir.nodes for ref in n.contains if ref in node_map}
        lines = ["@startuml"]

        def emit(node, indent: str) -> None:
            kw = _NODE_KW.get(node.kind, "node")
            lines.append(f'{indent}{kw} "{node.label}" as {node.id} {{')
            for ref in node.contains:
                if ref in art_map:
                    lines.append(f'{indent}  artifact "{art_map[ref].label}" as {ref}')
                elif ref in node_map:
                    emit(node_map[ref], indent + "  ")
            lines.append(f"{indent}}}")

        for node in ir.nodes:
            if node.id not in nested:
                emit(node, "")
        lines.append("")
        for conn in ir.connections:
            arrow = "..>" if conn.kind in ("deploy", "manifest") else "-->"
            line = f"{conn.from_} {arrow} {conn.to}"
            if conn.text:
                line += f" : {conn.text}"
            lines.append(line)
        lines.append("@enduml")
        return "\n".join(lines)
