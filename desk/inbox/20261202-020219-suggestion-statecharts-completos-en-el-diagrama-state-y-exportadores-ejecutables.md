---
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: Chatbot_Infra
# e.g., target_repo
target_project: IR
# ISO 8601 timestamp
created_at: '2026-12-02T02:02:19'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Statecharts completos en el diagrama state y exportadores ejecutables

_Describe the incoming message with enough evidence to triage._

Pedido: usar el tipo de diagrama 'state' para statecharts que luego se ejecutan.
1. Modelo state: regiones paralelas, inicial por compuesto, final con resultado/donedata, historia, entry/exit, transiciones internas y sin evento.
2. Milestones (meta = predicado sobre los datos de la instancia; no es un estado). En la transición: tipo de disparador (mensaje, evento de datos, temporizador, API) y decisor (llm, modelo clasificador, regla, persona).
3. Permitir claves x-* en estados y transiciones (hoy solo en metadata/activity), como válvula mientras llega lo anterior.
4. Que refs y atoms de cada estado lleguen a StateIR (hoy se pierden), y que las transiciones también acepten refs.
5. Exportadores ejecutables: scxml y YAML de python-statemachine 3.x; opcional JSON de XState.
6. Bug: 'specir diagram render <spec state> --renderer json' falla con TypeError (JsonRenderer / with_provenance). Reproducir con cualquier spec state mínimo.
7. Render: plantuml no dibuja estados compuestos de state; mermaid omite la acción (/ efecto) y la inicial interna.
8. Documentar que la clave 'on' de una transición va entre comillas en YAML ('on' se lee como True y el error 'Field required' confunde).
