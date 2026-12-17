---
sldb:
  by: agent
  at: '2026-12-17T01:11:35Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-16T22:11:18'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Cómo fluye un pill al código y a los átomos cuando su tarea se cierra

_Describe the incoming message with enough evidence to triage._

Decisión de JP (2026-12-16): cuando se cierra la tarea que usó un pill, lo que el pill tenía de estable fluye al código (un test, un lint, una regla) o a un átomo, y el pill se borra. Con los átomos en specIR (nota anterior: specIR dueño de átomos y specs), hay que acordar cómo funciona eso entre los dos repos.

Preguntas para specIR:
1. ¿Quién decide a dónde va cada parte del pill (how y how_not a una regla o un test, why a un átomo)? ¿Un juicio de un modelo, una persona, o una regla?
2. ¿Qué recibe specIR de deskops al cerrar: el pill entero, o un pedido de átomo ya redactado?
3. ¿Cómo queda el rastro: el átomo nuevo cita la tarea y el commit de cierre, y el pill borrado queda en git?
4. Si el pill fluye al código como test o lint, ¿specIR lo registra como materialización del átomo, anclada al código?

Relacionado: JP también decidió que el anclaje al código sirve para detectar mutaciones, no solo para documentar. Un pill o un átomo anclado a una función debe enterarse de que la función cambió, y ese cambio dispara un hook.

Principios completos: deskops docs/reconstruccion/principios.md (§6 y §7).
