"""python-statemachine 3.x (`statemachine.StateMachine`) desde la vista resuelta de un
statechart (o desde `StateIR`, como fallback).

La jerarquia se conserva: un compuesto es una clase anidada `State.Compound`, un paralelo
`State.Parallel` (sus regiones son compuestos anidados) y un `history` un
`HistoryState(HistoryType.SHALLOW|DEEP)`, con `initial=True` en el estado inicial de cada
region. Todas las transiciones se definen en la clase raiz con rutas punteadas
(`work.r1.a.to(work.r1.b)`), agrupadas por evento; una sin evento (SCXML la admite y
python-statemachine no: toda transicion es un evento) recibe el evento sintetico
`auto_<origen>_<destino>` y queda comentada como tal. `type=internal` se conserva como
comentario (la libreria no distingue interno/externo).

Declarado: `cond`, `action` y los `onentry`/`onexit` del spec son cadenas opacas, no
metodos; por eso cada nombre-usado-en-codigo genera un metodo stub en la clase raiz
(`cond` devuelve `True`, `action`/`enter`/`exit` no hacen nada), con el texto original en
un comentario. Hay que reemplazarlos por la logica real. Un `donedata` de final no tiene
equivalente directo en la libreria y queda como comentario sobre el estado.
`validate_trap_states = False` porque un statechart de specIR puede tener estados sin
salida que no son finales.
"""

from __future__ import annotations

import keyword
import re

from specir.visual.ir import ANY_STATE
from specir.visual.renderers.state_export_model import (
    ExportTransition, StateExport, py_identifier, to_state_export,
)

_UNSAFE = re.compile(r"[^A-Za-z0-9_]")


class _Stubs:
    """Nombres de metodos para cond/action/enter/exit, unicos y sin pisar estados ni eventos."""

    def __init__(self, taken: set[str]):
        self.taken = set(taken)
        self.cond_methods: dict[str, str] = {}
        self.action_methods: dict[str, str] = {}
        self.counter = 0

    def _name(self, raw: str, prefix: str) -> str:
        if raw.isidentifier() and not keyword.iskeyword(raw) and raw not in self.taken:
            return raw
        self.counter += 1
        base = f"{prefix}_{self.counter}"
        name, num = base, 2
        while name in self.taken:
            name = f"{base}_{num}"
            num += 1
        return name

    def cond(self, cond: str) -> str:
        if cond not in self.cond_methods:
            name = self._name(cond, "_cond")
            self.cond_methods[cond] = name
            self.taken.add(name)
        return self.cond_methods[cond]

    def action(self, action: str) -> str:
        if action not in self.action_methods:
            name = self._name(action, "_action")
            self.action_methods[action] = name
            self.taken.add(name)
        return self.action_methods[action]


def _machine_class_name(export: StateExport) -> str:
    name = _UNSAFE.sub("_", export.title or "") or "StateChart"
    if name[0].isdigit():
        name = "_" + name
    if keyword.iskeyword(name):
        name += "_"
    return name if name.endswith("Machine") else f"{name}Machine"


def _state_args(export: StateExport, node, stubs: _Stubs, is_initial: bool = False) -> str:
    args: list[str] = []
    if is_initial:
        args.append("initial=True")
    if node.kind == "final":
        args.append("final=True")
    if node.onentry:
        names = ", ".join(repr(stubs.action(a)) for a in node.onentry)
        args.append(f"enter=[{names}]" if len(node.onentry) > 1 else f"enter={names}")
    if node.onexit:
        names = ", ".join(repr(stubs.action(a)) for a in node.onexit)
        args.append(f"exit=[{names}]" if len(node.onexit) > 1 else f"exit={names}")
    return ", ".join(args)


def _node_is_initial(export: StateExport, node, parent) -> bool:
    in_parallel = parent is not None and parent.kind == "parallel"
    return not in_parallel and (
        node.is_initial
        or (parent is not None and parent.initial_child == node.id)
        or (parent is None and export.initial == node.id))


def _emit_history_node(node, py: str, lines: list[str], indent: str) -> None:
    htype = "DEEP" if (node.history_type or "").lower() == "deep" else "SHALLOW"
    lines.append(f"{indent}# history {node.history_type or 'shallow'}: {node.label}")
    lines.append(f"{indent}{py} = HistoryState(HistoryType.{htype})")


def _compound_kw(node, stubs: _Stubs, is_initial: bool) -> str:
    kw = ", initial=True" if is_initial else ""
    if node.onentry:
        names = ", ".join(repr(stubs.action(a)) for a in node.onentry)
        kw += f", enter=[{names}]" if len(node.onentry) > 1 else f", enter={names}"
    if node.onexit:
        names = ", ".join(repr(stubs.action(a)) for a in node.onexit)
        kw += f", exit=[{names}]" if len(node.onexit) > 1 else f", exit={names}"
    return kw


def _emit_compound_node(export: StateExport, node, stubs: _Stubs, lines: list[str], indent: str, py: str, is_initial: bool) -> None:
    base = "State.Parallel" if node.kind == "parallel" else "State.Compound"
    kw = _compound_kw(node, stubs, is_initial)
    lines.append(f"{indent}class {py}({base}{kw}):")
    for child_id in node.children:
        _emit_node(export, export.nodes[child_id], stubs, lines, indent + "    ")


def _emit_node(export: StateExport, node, stubs: _Stubs, lines: list[str], indent: str) -> None:
    py = export.py_id(node.id)
    parent = export.nodes.get(node.parent or "")
    is_initial = _node_is_initial(export, node, parent)
    if node.kind == "history":
        _emit_history_node(node, py, lines, indent)
        return
    if node.children:
        _emit_compound_node(export, node, stubs, lines, indent, py, is_initial)
        return
    if node.donedata is not None:
        lines.append(f"{indent}# donedata: {node.donedata!r}")
    args = _state_args(export, node, stubs, is_initial)
    lines.append(f"{indent}{py} = State({args})" if args else f"{indent}{py} = State()")


def _event_name(export: StateExport, t: ExportTransition, taken: set[str]) -> str:
    if t.event:
        raw = str(t.event).strip().split()[0]  # SCXML admite una lista; la libreria, un evento
        name = py_identifier(raw)
    else:
        name = py_identifier(f"auto_{t.source}_{t.target}")
    if name in taken:  # un evento no puede pisar un estado raiz ni otro evento distinto
        candidate, num = f"{name}_event", 2
        while candidate in taken:
            candidate = f"{name}_event{num}"
            num += 1
        name = candidate
    taken.add(name)
    return name


def _transition_expr(export: StateExport, t: ExportTransition, stubs: _Stubs, source_id: str) -> str:
    src = export.py_path(source_id)
    dst = export.py_path(t.target) or py_identifier(t.target)
    kwargs: list[str] = []
    if t.cond:
        kwargs.append(f"cond={stubs.cond(str(t.cond))!r}")
    if t.action:
        kwargs.append(f"on={stubs.action(str(t.action))!r}")
    suffix = f", {', '.join(kwargs)}" if kwargs else ""
    return f"{src}.to({dst}{suffix})"


def _sources(export: StateExport, t: ExportTransition) -> list[str]:
    if t.source == ANY_STATE or t.source not in export.nodes:
        return [n.id for n in export.leaves() if n.kind != "final" and n.id != t.target]
    return [t.source]


def _group_transitions(export, taken_events):
    grouped: dict[str, list[tuple[ExportTransition, str]]] = {}
    order: list[str] = []
    notes: list[str] = []
    for t in export.transitions:
        src_node = export.nodes.get(t.source)
        if src_node is not None and src_node.kind == "final":
            notes.append(f"    # omitida (origen final): {t.source} -> {t.target} ({t.event or 'sin evento'})")
            continue
        event = _event_name(export, t, taken_events)
        if event not in grouped:
            grouped[event] = []
            order.append(event)
        for source_id in _sources(export, t):
            grouped[event].append((t, source_id))
        _transition_notes(t, event, notes)
    return grouped, order, notes


def _transition_notes(t, event: str, notes: list[str]) -> None:
    if not t.event:
        notes.append(f"    # sin evento en SCXML: {t.source} -> {t.target} (evento sintetico {event})")
    if t.type == "internal":
        notes.append(f"    # type=internal, sin equivalente en python-statemachine: {t.source} -> {t.target}")
    if t.trigger_type or t.decider:
        notes.append(f"    # trigger_type={t.trigger_type!r} decider={t.decider!r}: {t.source} -> {t.target}")


def _stub_lines(stubs) -> list[str]:
    lines: list[str] = []
    for cond, method in stubs.cond_methods.items():
        lines.append(f"    def {method}(self):  # cond: {cond!r} (stub: devuelve True)")
        lines.append("        return True")
    for action, method in stubs.action_methods.items():
        lines.append(f"    def {method}(self):  # action/enter/exit: {action!r} (stub vacio)")
        lines.append("        pass")
    return lines


def python_statemachine_from_export(export: StateExport) -> str:
    root_py_ids = {export.py_id(r) for r in export.roots}
    stubs = _Stubs(root_py_ids | set(export.py_ids.values()))
    lines = [
        '"""Generado por specir desde la vista resuelta de un statechart; no editar a mano."""',
        "",
        "from statemachine import HistoryState, HistoryType, State, StateMachine",
        "",
        "",
        f"class {_machine_class_name(export)}(StateMachine):",
        "    validate_trap_states = False",
        "",
    ]
    for root_id in export.roots:
        _emit_node(export, export.nodes[root_id], stubs, lines, "    ")
    # stubs se completa al emitir transiciones/enter/exit: los enter/exit ya pidieron nombres arriba
    grouped, order, notes = _group_transitions(export, set(root_py_ids))
    if notes:
        lines.append("")
        lines.extend(notes)
    for event in order:
        exprs = [_transition_expr(export, t, stubs, sid) for t, sid in grouped[event]]
        if exprs:
            lines.append(f"    {event} = {' | '.join(exprs)}")
    stub_lines = _stub_lines(stubs)
    if stub_lines:
        lines.append("")
        lines.extend(stub_lines)
    return "\n".join(lines) + "\n"


class PythonStatemachineRenderer:
    """`--renderer python-statemachine`: codigo python-statemachine 3.x de un spec `state`."""

    def render(self, source) -> str:
        return python_statemachine_from_export(to_state_export(source, "PythonStatemachineRenderer"))


__all__ = ["PythonStatemachineRenderer", "python_statemachine_from_export"]
