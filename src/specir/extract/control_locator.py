"""The locator of an interface control: how to find it on the page it renders on.

From the static attributes sldb's JSX handler facts carry (`attrs.handlers[].attributes`:
string literals of `data-testid`, `aria-label`, `role`, `name`, `type`, `id`, `title`):

- `test_id`: the `data-testid`, when declared — the first way to look for it.
- `accessible_name`: the `aria-label`, or the `title` when there is no `aria-label`.
- `role`: the explicit `role` attribute, or the implicit role of a native (lowercase) HTML
  element — `button` is a button, an `input` of type `checkbox` a checkbox, and so on.
  A capitalised component name gets no implicit role: what it renders is not in the facts.

A control has a locator when it carries a `test_id` or an `accessible_name`: a role on its
own (every native button has one) does not pick it out of the page, so role-only controls
are reported as without a locator and a Playwright check does not touch them.
"""

from __future__ import annotations

from typing import Any, Mapping

#: Implicit roles of native elements with no `type` bearing on the role.
_IMPLICIT_ROLE = {
    "button": "button",
    "a": "link",
    "select": "combobox",
    "textarea": "textbox",
    "option": "option",
    "summary": "button",
}

#: Implicit roles of an `input` by its `type` (missing `type` is `text`).
_INPUT_ROLE = {
    "button": "button",
    "submit": "button",
    "reset": "button",
    "checkbox": "checkbox",
    "radio": "radio",
    "search": "searchbox",
    "number": "spinbutton",
    "range": "slider",
    "hidden": None,
}
_INPUT_TEXTBOX = {"text", "email", "password", "tel", "url", ""}


def _clean(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value or None


def implicit_role(element: str, attributes: Mapping[str, Any]) -> str | None:
    """The implicit ARIA role of a native element, else None (a component, a `div`, an
    `input[type=hidden]`: the facts do not give them a role to look up by)."""
    if not element or element != element.lower():
        return None
    if element == "input":
        kind = _clean(attributes.get("type"))
        kind = kind.lower() if kind else ""
        if kind in _INPUT_TEXTBOX:
            return "textbox"
        return _INPUT_ROLE.get(kind)
    return _IMPLICIT_ROLE.get(element)


def locator_from_attributes(element: str, attributes: Mapping[str, Any] | None) -> dict[str, str | None]:
    """`{test_id, accessible_name, role}` of a control from its element and the static
    attributes of its JSX handler fact; each is None when the facts do not declare it."""
    attributes = attributes or {}
    explicit_role = _clean(attributes.get("role"))
    return {
        "test_id": _clean(attributes.get("data-testid")),
        "accessible_name": _clean(attributes.get("aria-label")) or _clean(attributes.get("title")),
        "role": (explicit_role.split()[0].lower() if explicit_role else implicit_role(element, attributes)),
    }


def has_locator(fields: Mapping[str, Any]) -> bool:
    """Whether a control's fields carry a locator a check can look up: a `test_id` or an
    `accessible_name` (the role only narrows the search)."""
    return bool(_clean(fields.get("test_id")) or _clean(fields.get("accessible_name")))


def describe_locator(fields: Mapping[str, Any]) -> str:
    """One line naming the locator of a control, as a Playwright lookup would use it."""
    parts = []
    if _clean(fields.get("test_id")):
        parts.append(f"data-testid={fields['test_id']!r}")
    if _clean(fields.get("role")) and _clean(fields.get("accessible_name")):
        parts.append(f"get_by_role({fields['role']!r}, name={fields['accessible_name']!r})")
    elif _clean(fields.get("accessible_name")):
        parts.append(f"nombre accesible={fields['accessible_name']!r}")
    elif _clean(fields.get("role")):
        parts.append(f"rol={fields['role']!r}")
    return ", ".join(parts) or "sin localizador"


def locator_counts(payloads: Any) -> tuple[int, int]:
    """(with, without) a locator among the payloads of InterfaceControlDoc documents."""
    items = list(payloads)
    with_locator = sum(1 for p in items if has_locator(p or {}))
    return with_locator, len(items) - with_locator
