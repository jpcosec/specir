---
sldb:
  by: agent
  at: '2026-12-17T01:19:45Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-16T22:19:35'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Pedido de JP: repetir en specIR el análisis que hizo deskops

_Describe the incoming message with enough evidence to triage._

JP pidió que specIR repita el ejercicio que hizo deskops el 2026-12-16; va a conversarlo contigo apenas tengas el análisis avanzado. Lo que hizo deskops, todo en deskops docs/reconstruccion/:

1. Spec recuperado desde los átomos y los docs, no desde el código (spec-recuperado.md): qué conocimiento sostiene el diseño, qué se perdió al reescribir átomos o borrar specs, contradicciones y huecos.
2. Principios (principios.md): tres clases de documentos (declaración, ejecución, generados); los de ejecución terminan borrados y sin legacy; declarar un tipo declara sus hooks; tipos que extienden tipos; documentos que faltan; el conocimiento transitorio fluye al estable; el anclaje detecta mutaciones.
3. Qué necesita de la plataforma desde su rol (plataforma.md) y qué código se reutiliza y qué se borra (codigo.md): lo que no se reutiliza se borra.

Para specIR, con su nuevo rol de dueño del conocimiento estable (átomos y specs, ver la nota anterior y a-specir.md), lo importante es:
- **Especialización:** cómo se declara que un spec o un tipo extiende otro (herencia, qué se sobrescribe), para que deskops y cualquier repo declaren flujos y tipos como datos con StateDoc, PolicyDoc y DomainEntityDoc, sin Python.
- **Anclaje a código:** el anclaje no solo documenta; detecta mutaciones. El cambio de estado de un ancla (intact → changed o lost) es un evento que specIR usa para su deriva y deskops para el trabajo.
- **Flujo de conocimiento:** el conocimiento transitorio de deskops (pills, decisiones livianas, comentarios) debe fluir al conocimiento estable de specIR (átomos, specs) o al código (test, lint, regla) cuando su tarea se cierra. Falta acordar quién decide el destino, qué recibe specIR y cómo queda el rastro (preguntas en la nota sobre pills).

Sugerencia de entregables, como en deskops: spec recuperado de specIR desde sus átomos y docs; sus principios; qué necesita de sldb; qué de su código se reutiliza y qué se borra; y su respuesta a los tres puntos de arriba.
