---
sldb:
  by: agent
  at: '2026-12-21T23:08:38Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: kimun
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-21T20:08:24'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Calidad del código como aspecto de specIR: medir con herramientas y juzgar con reglas

_Describe the incoming message with enough evidence to triage._

Propuesta de JP (2026-12-21), desde kimun. Hoy la calidad del código (duplicación, complejidad, cohesión, tamaño y parámetros por función) la mide cada agente por su cuenta con herramientas instaladas en la máquina: radon (cc, mi, raw, hal), lizard, cohesion (LCOM), jscpd, symilar, ruff (C901, PLR0911, PLR0912, PLR0913, PLR0915) y pylint (R0902, R0903, R0904, R0913). Esa lista vivía en un CLAUDE.md global; ningún otro agente ni repo la ve.

Idea: que sea un aspecto más de specIR. Las herramientas miden y escriben los resultados como hechos anclados al código (por función o módulo); specIR los juzga con reglas SHACL cuyos umbrales se declaran (p. ej. complejidad ciclomática por función, duplicación en líneas, parámetros por función). Así 'cumple su spec de calidad' se contesta con el mismo mecanismo que el resto, y los umbrales viven en una declaración y no en la memoria de un agente.

Ninguna herramienta dice 'aquí va una clase o herencia': detectan síntomas (listas largas de parámetros, los mismos parámetros repetidos en varias funciones, cadenas de if por tipo, estado global, clases poco cohesivas). Pasar del síntoma al patrón (Fowler) es una regla aparte y se aplicaría sobre la medición.

Cuestiones abiertas para specIR: qué vocabulario usar para las mediciones (¿un vocabulario de métricas de código, o el que ya use el aspecto de testeo con EARL?), y si el extractor de hechos vive en un lector del plugin o en una herramienta externa.
