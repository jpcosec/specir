"""Piezas que comparten los renderers de texto que leen la vista resuelta de sldb."""
from __future__ import annotations

from typing import Any

from sldb.api import AddressError, normalize_address


def doc_name(doc: Any) -> str:
    """El nombre del documento que `doc` nombra, en cualquiera de las formas de su dirección; lo que no es una dirección queda igual."""
    text = str(doc or "")
    try:
        return normalize_address(text).document or text
    except AddressError:
        return text


def light(node: dict[str, Any], prop: str) -> str:
    """El valor de un estilo de nodo en el tema claro, o el valor plano si no tiene temas."""
    value = (node.get("style") or {}).get(prop)
    if isinstance(value, dict):
        return str(value.get("light") or "")
    return str(value or "")


def nest_index(view: dict[str, Any], ids: dict[str, str]):
    """Padre e hijos según los vínculos `nest`, y las aristas que se dibujan (las demás)."""
    parent: dict[str, str] = {}
    children: dict[str, list[str]] = {}
    links = [link for link in view.get("links") or [] if link.get("source") in ids and link.get("target") in ids]
    for link in links:
        if link.get("draw") == "nest":
            parent.setdefault(link["target"], link["source"])
            children.setdefault(link["source"], []).append(link["target"])
    edges = [link for link in links if link.get("draw") != "nest"]
    return parent, children, edges


def transition_text(link: dict[str, Any]) -> str:
    """El rótulo de una transición: label o event, con `[cond]` y `/ action` si no están ya."""
    data = link.get("data") or {}
    text = link.get("label") or data.get("event") or ""
    cond = data.get("cond")
    if cond and f"[{cond}]" not in text:
        text = f"{text} [{cond}]" if text else f"[{cond}]"
    if data.get("action") and data["action"] not in text:
        text = f"{text} / {data['action']}".strip(" /")
    return text


def view_index(view: dict[str, Any], safe_ids):
    """Nodos, ids seguras, nodo por doc, padre, hijos y aristas de una vista resuelta."""
    nodes = list(view.get("nodes") or [])
    ids = safe_ids(nodes)
    by_doc = {node["doc"]: node for node in nodes if node.get("doc")}
    parent, children, edges = nest_index(view, ids)
    return nodes, ids, by_doc, parent, children, edges
