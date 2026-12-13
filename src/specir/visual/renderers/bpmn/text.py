"""Medida y ajuste de texto para las cajas BPMN."""
from __future__ import annotations

import re

from specir.visual.renderers.bpmn.constants import (
    CHAR_W_LOWER, CHAR_W_NARROW, CHAR_W_WIDE, LINE_H, NOTE_MAX_W, SUB_MIN_H, SUB_MIN_W,
    TASK_MAX_W, TASK_MIN_H, TASK_MIN_W, TASK_PAD, _NARROW_CHARS, _WIDE_LOWER,
)

def _ncname(raw: str) -> str:
    """An XML NCName from a step id: invalid characters become `_`."""
    s = re.sub(r"[^A-Za-z0-9_.-]", "_", raw)
    if not s or not re.match(r"[A-Za-z_]", s[0]):
        s = "_" + s
    return s


def _char_w(ch: str) -> float:
    """Estimated advance of `ch` in Arial 14px."""
    if ch in _NARROW_CHARS:
        return CHAR_W_NARROW
    if ch.isupper() or ch == "_" or ch in _WIDE_LOWER:
        return CHAR_W_WIDE
    return CHAR_W_LOWER


def _text_w(text: str) -> float:
    """Estimated rendered width of `text` in Arial 14px."""
    return sum(_char_w(ch) for ch in text)


def _task_box(label: str) -> tuple[int, int]:
    """A task box sized to its label: wrapped at most at TASK_MAX_W, at least TASK_MIN_W wide."""
    longest = max((_text_w(word) for word in label.split()), default=CHAR_W_LOWER)
    natural = longest + TASK_PAD
    w = int(min(TASK_MAX_W, max(TASK_MIN_W, natural)))
    lines = _wrap(label, w - TASK_PAD + 4)
    return w, max(TASK_MIN_H, lines * LINE_H + 24)


def _note_box(text: str) -> tuple[int, int]:
    """(width, height) of a text annotation: wrapped at NOTE_MAX_W, never narrower than its
    longest word, plus room for the annotation bracket and its padding on each side."""
    w = int(min(NOTE_MAX_W, _text_w(text) + 8))
    w = max(w, int(min(NOTE_MAX_W, max((_text_w(word) for word in text.split()), default=0) + 8)))
    return w + 14, _wrap(text, w - 4) * LINE_H + 14


def _label_block(text: str, max_w: int) -> tuple[int, int]:
    """Width and height of an external label wrapped at `max_w`."""
    if not text:
        return 0, 0
    w = int(min(max_w, _text_w(text) + 8))
    w = max(w, int(min(max_w, max((_text_w(word) for word in text.split()), default=0) + 8)))
    return w, _wrap(text, w - 4) * LINE_H


def _sub_box(label: str) -> tuple[int, int]:
    """A collapsed subprocess: compact by default, growing with its label."""
    natural = _text_w(label) + TASK_PAD
    w = int(min(TASK_MAX_W, max(SUB_MIN_W, natural)))
    lines = _wrap(label, w - TASK_PAD + 4)
    return w, max(SUB_MIN_H, lines * LINE_H + 24)


def _wrap(text: str, width_px: float) -> int:
    """Number of lines `text` takes when word-wrapped in `width_px`."""
    width = max(CHAR_W_NARROW, float(width_px))
    lines, current = 1, 0.0
    for word in text.split():
        w = _text_w(word)
        if current and current + CHAR_W_NARROW + w <= width:
            current += CHAR_W_NARROW + w
            continue
        if current:
            lines += 1
            current = 0.0
        while w > width:  # only a word wider than the whole line is broken
            w -= width
            lines += 1
        current = w
    return lines

