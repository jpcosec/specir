"""spec2viz `tests/test_ir.py` ported to specIR's IR (SV-B01)."""

from specir.visual.ir import (
    MatrixIR, Stage, Row, Span,
    SequenceIR, Participant, Message,
    StateIR, StateNode, Transition,
)


def test_matrix_ir():
    ir = MatrixIR(
        title="T",
        stages=[Stage("s1", 0, "S1")],
        rows=[Row("C1", "C1", 0, 0)],
        spans=[Span("C1", 0, 0, 1, "core")],
    )
    assert ir.stages[0].index == 0
    assert ir.spans[0].end == 1


def test_sequence_ir():
    ir = SequenceIR(
        title="T",
        participants=[Participant("User", "actor")],
        messages=[Message(0, "User", "App", "hello")],
    )
    assert ir.messages[0].kind == "sync"


def test_state_ir():
    ir = StateIR("T", "Order", "new",
                 [StateNode("new", "New")],
                 [Transition("new", "done", "complete")])
    assert ir.transitions[0].cond is None
