---
# unclear | suggestion
kind: unclear
# e.g., other_repo
sender_project: hbc_latina
# e.g., target_repo
target_project: IR
# ISO 8601 timestamp
created_at: '2026-11-30T00:38:50'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir: el renderer BPMN no dibuja carriles ni tipos de tarea que spec2viz sí

_Describe the incoming message with enough evidence to triage._

Desde hbc_latina, 2026-11-30. Un spec de actividad con 'partition' por paso y kinds start/end/user/service/manual/send/receive (docs/proceso/diagramas/specs/facturacion-actual.yml en hbc_latina) renderizado con 'python -m specir.cli diagram render <spec> --renderer bpmn' sale sin pool ni lanes, con todos los pasos como task genérico y start/end como tarea. El mismo spec con 'spec2viz diagram render --renderer bpmn' dibuja el pool, un lane por partition y los tipos BPMN (README de spec2viz, 'Lanes' y 'Kinds'). Es un hueco de paridad por capacidades del renderer bpmn de specir (src/specir/visual/renderers/bpmn.py no tiene lanes). Mientras tanto hbc_latina renderiza con spec2viz. Además 'specir' no está en el PATH (se corrió con PYTHONPATH=src). No urgente.
