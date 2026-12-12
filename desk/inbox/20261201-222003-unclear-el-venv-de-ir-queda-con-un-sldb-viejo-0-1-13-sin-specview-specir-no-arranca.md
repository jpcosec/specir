---
sldb:
  by: agent
  at: '2026-12-12T21:44:14Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: IR
# e.g., target_repo
target_project: IR
# ISO 8601 timestamp
created_at: '2026-12-01T22:20:03'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T18:44:14'
# why the note was acknowledged; empty when no reason was given
ack_reason: pyproject pide structuredLanguageDB>=0.1.16 (2451b3c). sldb no sube la
  versión con cada cambio de API, así que el mínimo no distingue cambios posteriores
  a 0.1.16.
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El venv de IR queda con un sldb viejo (0.1.13) sin SpecView: specir no arranca

_Describe the incoming message with enough evidence to triage._

specir fallaba con ImportError: SpecView (src/specir/visual/catalog/atoms.py importa SpecView de sldb.api.matching). El venv de IR tenía structuredLanguageDB 0.1.13 instalado como paquete, sin ese símbolo, mientras el checkout local de sldb (27de72183) sí lo tiene. pyproject pide structuredLanguageDB sin versión mínima ni fuente local. Arreglo aplicado en esta máquina (01-12): uv pip install -e /home/jp/proyectos/SLDB_1/sldb[mcp,code,postgres] en .venv, y ~/.local/bin/specir apunta a .venv/bin/specir. Pedido genérico: fijar la versión mínima de structuredLanguageDB que trae sldb.api.matching.SpecView, o declarar [tool.uv.sources] con el sldb local, para que un uv sync no vuelva a dejar el venv roto.
