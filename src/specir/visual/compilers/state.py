from __future__ import annotations
from specir.visual.spec_models import StateDiagram
from specir.visual.ir import StateIR, StateNode, Transition


class StateCompiler:
    def compile(self, diagram: StateDiagram) -> StateIR:
        states = [StateNode(id=s.id, label=s.label, contains=s.contains, initial=s.id == diagram.data.initial) for s in diagram.data.states]
        transitions = [
            Transition(from_=t.from_, to=t.to, event=t.event, cond=t.cond, action=t.action, type=t.type)
            for t in diagram.data.transitions
        ]
        return StateIR(title=diagram.title, entity=diagram.data.entity,
                       initial=diagram.data.initial, states=states, transitions=transitions)
