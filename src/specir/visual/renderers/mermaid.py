from __future__ import annotations
import re
from specir.visual.ir import SequenceIR, StateIR, ComponentIR, ActivityIR, DeploymentIR
from specir.visual.exceptions import RenderError
from specir.visual.ir import ANY_STATE, ClassIR
from specir.visual.renderers.class_diagram import render_mermaid_class

# Mermaid sequence arrows. Return must be "-->>" (dashed). "<<--" is NOT
# valid mermaid and breaks the parser in the browser.
_SEQ_ARROW = {"sync": "->>", "async": "-->>", "return": "-->>"}
_PARTICIPANT_KW = {"actor": "actor", "database": "participant", "boundary": "participant"}


def _esc_label(text: object) -> str:
    """Escape text for a quoted mermaid label (node, subgraph, decision, edge).

    Mermaid treats '(', '{', '[' and bare '"' as syntax. Wrapping the label in
    double quotes handles brackets/parens; the inner '"' and angle brackets are
    replaced with mermaid HTML entities so they render literally instead of
    breaking the parser in the browser.
    """
    s = "" if text is None else str(text)
    return (
        s.replace("&", "#amp;")
        .replace('"', "#quot;")
        .replace("<", "#lt;")
        .replace(">", "#gt;")
    )


def _esc_message(text: object) -> str:
    """Escape text for an unquoted sequence message (after the ':').

    Sequence messages are not quoted, so only the HTML-significant angle
    brackets and ampersand must be neutralised; parentheses are safe here.
    ';' ends a statement in mermaid, so it must be escaped as an entity too.
    """
    s = "" if text is None else str(text)
    return (
        s.replace(";", "#59;")
        .replace("&", "#amp;")
        .replace("<", "#lt;")
        .replace(">", "#gt;")
    )


def _kind_classes(style_kinds: dict[str, dict], kind_of: dict[str, str]) -> list[str]:
    """`classDef` y `class` de mermaid desde `style.kinds` del spec (claves neutrales fill,
    stroke), resueltas con la misma precedencia que `resolve_view` (tema claro). Solo los kinds que
    algun elemento usa; sin `style.kinds` neutral no emite nada."""
    from specir.visual.notation_style import default_ink, resolve_style

    neutral = {k: {p: (v[p] if isinstance(v[p], dict) else str(v[p])) for p in ("fill", "stroke") if isinstance(v, dict) and v.get(p)}
               for k, v in style_kinds.items()}
    lines: list[str] = []
    for index, (kind, values) in enumerate((k, v) for k, v in neutral.items() if v):
        members = [eid for eid, ekind in kind_of.items() if ekind == kind]
        if not members:
            continue
        style = resolve_style(None, kind, {kind: values}, None)
        parts = [f"{prop}:{style[prop]['light']}" for prop in ("fill", "stroke") if prop in style]
        parts.append(f"color:{default_ink()['light']}")
        name = f"kind{index}"
        lines.append(f"    classDef {name} {','.join(parts)}")
        lines.append(f"    class {','.join(members)} {name}")
    return lines


# flowcharts con el layout ELK y aristas ortogonales (curva linear sobre los codos que calcula ELK):
# con nodos anidados o un nodo central, dagre cruza y curva las flechas largas y pisa los rotulos
FLOWCHART_CONFIG = "---\nconfig:\n  layout: elk\n  flowchart:\n    curve: linear\n---"


def _flowchart(direction: str = "TD") -> list[str]:
    """Cabecera de un flowchart: frontmatter de config (ELK, curva linear) y `flowchart <dir>`."""
    return [*FLOWCHART_CONFIG.split("\n"), f"flowchart {direction}"]


#: The id of the pseudostate that the transitions without a source state (`ANY_STATE`) leave.
ANY_STATE_ID = "__any_state"

_UNSAFE_STATE_ID = re.compile(r"[^A-Za-z0-9_]")


def _state_ids(ir: StateIR) -> dict[str, str]:
    """Map each state id to one the real mermaid engine (mmdc) accepts in `stateDiagram-v2`.

    mermaid's state lexer reads a '-' inside an id as the start of an arrow, so `post-draft` breaks
    `[*] --> post-draft`. Ids made only of letters, digits and '_' stay as they are (the spec2viz
    corpus keeps its output); any other character becomes '_', with a numeric suffix if two ids
    would collide. The label keeps the original text.
    """
    ids = [s.id for s in ir.states]
    ids += [c for s in ir.states for c in (s.contains or [])]
    ids += [ir.initial] if ir.initial else []
    ids += [t.from_ for t in ir.transitions if t.from_ != ANY_STATE] + [t.to for t in ir.transitions]
    taken = {i for i in ids if not _UNSAFE_STATE_ID.search(i)} | {ANY_STATE_ID}
    mapping: dict[str, str] = {}
    for original in dict.fromkeys(ids):
        if not _UNSAFE_STATE_ID.search(original):
            mapping[original] = original
            continue
        base = _UNSAFE_STATE_ID.sub("_", original)
        candidate, n = base, 2
        while candidate in taken:
            candidate, n = f"{base}_{n}", n + 1
        taken.add(candidate)
        mapping[original] = candidate
    return mapping



def _mermaid_act_node_lines(step, indent: str) -> list[str]:
    # decision y merge son rombos; una nota es un nodo aparte unido por una linea punteada
    if step.kind in ("start", "end"):
        out = [f"{indent}{step.id}([\"{_esc_label(step.label)}\"])"]
        if step.notes:
            out.append(f"{indent}{step.id}__note[\"{_esc_label(step.notes)}\"]:::note")
        return out
    if step.kind in ("decision", "merge"):
        # mermaid no acepta un rombo con rotulo vacio (el merge UML no lleva rotulo)
        out = [f"{indent}{step.id}{{\"{_esc_label(step.label) or ' '}\"}}"]
    else:
        out = [f"{indent}{step.id}[\"{_esc_label(step.label)}\"]"]
    if step.notes:
        out.append(f"{indent}{step.id}__note[\"{_esc_label(step.notes)}\"]:::note")
    return out


def _mermaid_act_dest(ir, by_id: dict, target: str) -> str:
    # el fin es un paso: las flechas llegan a ese paso (antes quedaba suelto)
    return target if target in by_id else ("__end" if target == ir.end else target)


def _mermaid_activity_nodes(ir) -> list[str]:
    lines: list[str] = []
    # particiones (swimlanes): un subgraph por particion, en orden de aparicion
    lanes: dict[str, list] = {}
    for step in ir.steps:
        if step.partition:
            lanes.setdefault(step.partition, []).append(step)
    for step in ir.steps:
        if not step.partition:
            lines.extend(_mermaid_act_node_lines(step, "    "))
    for index, (lane, steps) in enumerate(lanes.items()):
        lines.append(f'    subgraph __lane{index} ["{_esc_label(lane)}"]')
        for step in steps:
            lines.extend(_mermaid_act_node_lines(step, "        "))
        lines.append("    end")
    return lines


def _mermaid_activity_edges(ir, by_id: dict, end_step, own_end: bool, own_start: bool) -> list[str]:
    lines: list[str] = []
    if ir.end and not own_end:
        lines.append("    __end([End])")
    if ir.start and not own_start:
        lines.append(f"    __start --> {ir.start}")
    for step in ir.steps:
        if step.kind == "decision":
            for branch, target in step.branches.items():
                lines.append(f'    {step.id} -->|"{_esc_label(branch)}"| {_mermaid_act_dest(ir, by_id, target)}')
        elif step.next:
            lines.append(f"    {step.id} --> {_mermaid_act_dest(ir, by_id, step.next)}")
    if end_step is not None and not own_end:
        lines.append(f"    {end_step.id} --> __end")
    return lines


def _mermaid_activity_notes(ir) -> list[str]:
    lines = [f"    {step.id} -.- {step.id}__note" for step in ir.steps if step.notes]
    if lines:
        lines.append("    classDef note fill:#fff8c5,stroke:#9a6700,color:#1f2328")
    return lines


def _mermaid_activity_body(ir, by_id: dict, end_step, own_end: bool) -> list[str]:
    start_step = by_id.get(ir.start) if ir.start else None
    own_start = start_step is not None and start_step.kind == "start"
    return (_mermaid_activity_nodes(ir)
            + _mermaid_activity_edges(ir, by_id, end_step, own_end, own_start)
            + _mermaid_activity_notes(ir))


def _emit_mermaid_state(s, indent, lines, sid, state_map, initial) -> None:
    lines.append(f'{indent}state "{_esc_label(s.label)}" as {sid[s.id]}' + (' {' if s.contains else ''))
    if not s.contains:
        return
    for child_id in s.contains:
        if child_id in state_map:
            _emit_mermaid_state(state_map[child_id], indent + "    ", lines, sid, state_map, initial)
    # inicial interna del compuesto: el hijo marcado `initial` (o el `ir.initial` contenido)
    for child_id in s.contains:
        child = state_map.get(child_id)
        if child is not None and (child.initial or child_id == initial):
            lines.append(f"{indent}    [*] --> {sid[child_id]}")
    lines.append(f'{indent}}}')


def _mermaid_state_transitions(ir, sid) -> list[str]:
    lines: list[str] = []
    for t in ir.transitions:
        label = t.event or ""
        if t.cond:
            label += f" [{t.cond}]" if label else f"[{t.cond}]"
        if t.action and t.action not in label:
            label += f" / {t.action}"
        source = ANY_STATE_ID if t.from_ == ANY_STATE else sid[t.from_]
        lines.append(f"    {source} --> {sid[t.to]} : {_esc_message(label)}")
    return lines



def activity_own_steps(ir, by_id):
    """Los pasos de inicio y fin, y si son el propio evento: un paso `kind: start`/`kind: end`
    nombrado por start/end es el evento (con su rotulo); si no, Start/End aparte, como en spec2viz."""
    start_step = by_id.get(ir.start) if ir.start else None
    end_step = by_id.get(ir.end) if ir.end else None
    own_start = start_step is not None and start_step.kind == "start"
    own_end = end_step is not None and end_step.kind == "end"
    return start_step, end_step, own_start, own_end


def dispatch_ir(ir, handlers, renderer: str) -> str:
    """Llama al handler del tipo de IR, o falla nombrando el renderer."""
    for model, handler in handlers.items():
        if isinstance(ir, model):
            return handler(ir)
    raise RenderError(f"{renderer} cannot render {type(ir).__name__}")

class MermaidRenderer:
    def render(self, ir) -> str:
        if isinstance(ir, dict):  # vista resuelta de sldb (`sldb.api.notations.resolve_view`)
            return self._render_view(ir)
        handlers = {
            ClassIR: render_mermaid_class,
            SequenceIR: self._sequence,
            StateIR: self._state,
            ComponentIR: self._component,
            ActivityIR: self._activity,
            DeploymentIR: self._deployment,
        }
        return dispatch_ir(ir, handlers, "MermaidRenderer")

    @staticmethod
    def _render_view(ir) -> str:
        from specir.visual.renderers.view_mermaid import (
            view_to_mermaid, view_to_mermaid_activity, view_to_mermaid_class,
        )

        # el exporte de texto despacha clase/actividad a su sintaxis propia; el
        # flowchart generico de `view_to_mermaid` queda para el catalogo
        handlers = {
            "class": view_to_mermaid_class,
            "activity": view_to_mermaid_activity,
        }
        return handlers.get(ir.get("diagram_type"), view_to_mermaid)(ir)

    def _sequence(self, ir: SequenceIR) -> str:
        lines = ["sequenceDiagram"]
        for p in ir.participants:
            kw = _PARTICIPANT_KW.get(p.kind, "participant")
            lines.append(f"    {kw} {p.id}")
        # Consecutive messages sharing a group render as one labeled block.
        current = None
        for msg in ir.messages:
            if msg.group != current:
                if current is not None:
                    lines.append("    end")
                if msg.group is not None:
                    lines.append("    rect rgba(127, 127, 127, 0.1)")
                    lines.append(f"    Note over {msg.from_},{msg.to}: {_esc_message(msg.group)}")
                current = msg.group
            arrow = _SEQ_ARROW.get(msg.kind, "->>")
            text = msg.message if not msg.condition else f"{msg.message} [{msg.condition}]"
            lines.append(f"    {msg.from_}{arrow}{msg.to}: {_esc_message(text)}")
        if current is not None:
            lines.append("    end")
        return "\n".join(lines)

    def _state(self, ir: StateIR) -> str:
        lines = ["stateDiagram-v2"]
        sid = _state_ids(ir)
        state_map = {s.id: s for s in ir.states}
        children_ids = {child for s in ir.states if s.contains for child in s.contains}
        for s in ir.states:
            if s.id not in children_ids:
                _emit_mermaid_state(s, "    ", lines, sid, state_map, ir.initial)
        # una transicion sin estado de origen (ANY_STATE) sale de un pseudoestado `*` punteado
        if any(t.from_ == ANY_STATE for t in ir.transitions):
            lines.append(f'    state "{ANY_STATE}" as {ANY_STATE_ID}')
            lines.append("    classDef anyState stroke-dasharray:4 4")
            lines.append(f"    class {ANY_STATE_ID} anyState")
        top_initial = ir.initial if ir.initial and ir.initial not in children_ids else next((s.id for s in ir.states if s.id not in children_ids and s.initial), "")
        if top_initial:
            lines.append(f"    [*] --> {sid[top_initial]}")
        lines.extend(_mermaid_state_transitions(ir, sid))
        return "\n".join(lines)

    def _component(self, ir: ComponentIR) -> str:
        lines = _flowchart("TD")
        child_ids = {child for node in ir.nodes for child in node.contains}

        def render_node(node_id, indent="    "):
            node = next((n for n in ir.nodes if n.id == node_id), None)
            if not node:
                lines.append(f"{indent}{node_id}")
                return
            label = _esc_label(node.label or node.id)
            if not node.contains:
                lines.append(f"{indent}{node.id}[\"{label}\"]")
            else:
                lines.append(f"{indent}subgraph {node.id} [\"{label}\"]")
                for child_id in node.contains:
                    render_node(child_id, indent + "    ")
                lines.append(f"{indent}end")

        for node in ir.nodes:
            if node.id not in child_ids:
                render_node(node.id)

        for edge in ir.edges:
            label = edge.label or edge.relation
            if label:
                lines.append(f'    {edge.from_} -->|"{_esc_label(label)}"| {edge.to}')
            else:
                lines.append(f"    {edge.from_} --> {edge.to}")
        lines.extend(_kind_classes(ir.style_kinds, {n.id: n.kind for n in ir.nodes}))
        lines.extend(f'    click {n.id} href "{_esc_label(n.href)}"' for n in ir.nodes if n.href)
        return "\n".join(lines)

    def _activity(self, ir: ActivityIR) -> str:
        by_id = {step.id: step for step in ir.steps}
        start_step, end_step, own_start, own_end = activity_own_steps(ir, by_id)
        lines = _flowchart("TD")
        if ir.start and not own_start:
            lines.append("    __start([Start])")
        lines.extend(_mermaid_activity_body(ir, by_id, end_step, own_end))
        lines.extend(_kind_classes(ir.style_kinds, {st.id: st.kind for st in ir.steps}))
        return "\n".join(lines)

    def _deployment(self, ir: DeploymentIR) -> str:
        art_map = {a.id: a for a in ir.artifacts}
        node_map = {n.id: n for n in ir.nodes}
        nested = {ref for n in ir.nodes for ref in n.contains if ref in node_map}
        lines = _flowchart("TD")

        def emit(node, indent: str) -> None:
            # un nodo es un subgraph; dentro, sus artefactos y sus nodos hijos (anidados)
            lines.append(f'{indent}subgraph {node.id} ["{_esc_label(node.label)}"]')
            for ref in node.contains:
                if ref in art_map:
                    lines.append(f'{indent}    {ref}["{_esc_label(art_map[ref].label)}"]')
                elif ref in node_map:
                    emit(node_map[ref], indent + "    ")
            lines.append(f"{indent}end")

        for node in ir.nodes:
            if node.id not in nested:
                emit(node, "    ")
        for conn in ir.connections:
            label = conn.text
            arrow = "-.->" if conn.kind in ("deploy", "manifest") else "-->"
            if label:
                lines.append(f'    {conn.from_} {arrow}|"{_esc_label(label)}"| {conn.to}')
            else:
                lines.append(f"    {conn.from_} {arrow} {conn.to}")
        lines.extend(_kind_classes(ir.style_kinds, {**{a.id: a.kind for a in ir.artifacts}, **{n.id: n.kind for n in ir.nodes}}))
        return "\n".join(lines)
