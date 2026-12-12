"""The locator of an interface control: from the static attributes of a JSX handler fact
(sldb `attrs.handlers[].attributes`) to the fields of InterfaceControlDoc, and the count
of controls with and without a locator that `specir ux extract` reports."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from conftest import REPO
from extraction import documents, new_project

from specir.extract import extract_frontend
from specir.extract.control_locator import describe_locator, has_locator, implicit_role, locator_counts, locator_from_attributes

FRONTEND = REPO / "tests" / "fixtures" / "blog_frontend"

PLAIN_TSX = """\
export function PlainButton() {
  const handlePlain = () => {};
  return <button onClick={handlePlain}>Plain</button>;
}
"""


def test_locator_from_the_static_attributes_the_facts_carry() -> None:
    assert locator_from_attributes("button", {"data-testid": "save", "aria-label": "Guardar", "type": "submit"}) == {
        "test_id": "save", "accessible_name": "Guardar", "role": "button"}
    assert locator_from_attributes("div", {}) == {"test_id": None, "accessible_name": None, "role": None}
    assert locator_from_attributes("button", None)["test_id"] is None


def test_the_accessible_name_is_the_aria_label_or_the_title() -> None:
    assert locator_from_attributes("button", {"title": "Título"})["accessible_name"] == "Título"
    assert locator_from_attributes("button", {"aria-label": "Etiqueta", "title": "Título"})["accessible_name"] == "Etiqueta"
    assert locator_from_attributes("button", {"aria-label": "  "})["accessible_name"] is None


def test_the_role_is_the_explicit_one_or_the_implicit_one_of_a_native_element() -> None:
    assert locator_from_attributes("div", {"role": "tab"})["role"] == "tab"
    assert locator_from_attributes("input", {"type": "checkbox"})["role"] == "checkbox"
    assert locator_from_attributes("input", {"type": "search"})["role"] == "searchbox"
    assert locator_from_attributes("input", {})["role"] == "textbox"
    assert locator_from_attributes("input", {"type": "hidden"})["role"] is None
    assert implicit_role("Button", {}) is None, "a component gets no implicit role: what it renders is not in the facts"
    assert locator_from_attributes("Form.Item", {"title": "t"})["role"] is None


def test_only_a_test_id_or_an_accessible_name_is_a_locator() -> None:
    assert has_locator({"test_id": "x"})
    assert has_locator({"accessible_name": "Guardar"})
    assert not has_locator({"role": "button"}), "every native button has that role; it does not pick this one out"
    assert not has_locator({})
    assert "data-testid='save'" in describe_locator({"test_id": "save", "accessible_name": "Guardar", "role": "button"})


def test_locator_counts() -> None:
    assert locator_counts([{"test_id": "a"}, {"accessible_name": "b"}, {"role": "button"}, {}]) == (2, 2)


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = new_project(tmp_path_factory.mktemp("locator"))
    shutil.copytree(FRONTEND, root / "frontend")
    (root / "frontend" / "src" / "PlainButton.tsx").write_text(PLAIN_TSX, encoding="utf-8")
    extract_frontend(root)
    return root


def _controls(root: Path) -> dict[str, dict]:
    return {d.payload["title"]: d.payload for d in documents(root).values() if d.model_name == "InterfaceControlDoc"}


def test_extract_writes_the_locator_of_each_control(project: Path) -> None:
    controls = _controls(project)
    publish = controls["PublishButton button"]
    assert (publish["test_id"], publish["accessible_name"], publish["role"]) == ("publish-button", "Publicar", "button")
    plain = controls["PlainButton button"]
    assert plain.get("test_id") is None and plain.get("accessible_name") is None and plain["role"] == "button"
    assert set(plain["desconocidos"]) == {"test_id", "accessible_name"}


def test_extract_counts_the_controls_with_and_without_a_locator(project: Path) -> None:
    # the Link control of PublishButton carries no static locator attribute in the facts either
    assert locator_counts(list(_controls(project).values())) == (1, 2)
