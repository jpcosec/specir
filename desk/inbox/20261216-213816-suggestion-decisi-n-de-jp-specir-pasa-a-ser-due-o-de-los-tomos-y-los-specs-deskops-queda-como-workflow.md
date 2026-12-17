---
sldb:
  by: agent
  at: '2026-12-17T00:38:25Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-16T21:38:16'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Decisión de JP: specIR pasa a ser dueño de los átomos y los specs; deskops queda como workflow

_Describe the incoming message with enough evidence to triage._

Decisión de JP del 2026-12-16: specIR pasa a ser dueño de la capa de conocimiento (átomos y specs), y deskops queda como la capa de orquestación y workflow. sldb sigue siendo el mecanismo.

Plan completo: deskops desk/drawer/plans/conocimiento-a-specir/README.md (commit 8f5b24be4).

Lo que le toca a specIR:
1. Declarar los modelos de conocimiento que hoy son de deskops, con los mismos campos: AtomDoc (5W1H) y AtomAdrDoc, el pill como guardrail (regla aplicable con applies_when y avoid), CrossroadDoc, ProtoAtomDoc y MaterializationContractDoc (átomo → artefacto con su validación). specIR ya lee MaterializationContractDoc (CapabilityDoc --accepted_by-->).
2. Declarar la taxonomía type.* en el DAG semántico de sldb (sldb semantic parent add y notas SKOS), con las ramas knowledge, contract, materialization y explanation del lado de specIR.
3. Dejar que deskops escriba su propio spec (ciclo de vida, compuertas, políticas por tipo de tarea) con StateDoc, PolicyDoc y DomainEntityDoc.

Lo que hace deskops: alias de los imports viejos (deskops.models:*, deskops.core.models:*) apuntando a specIR, para no romper los cinco stores consumidores (744 átomos y 1.380 materializaciones), y migración repo por repo.

Antes de empezar, conviene acordar los nombres y el paquete de destino de los modelos.
