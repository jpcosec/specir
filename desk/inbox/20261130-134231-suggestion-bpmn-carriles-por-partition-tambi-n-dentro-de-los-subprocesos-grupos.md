---
sldb:
  by: agent
  at: '2026-12-09T20:32:28Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: mepu_ocs_dev
# e.g., target_repo
target_project: IR
# ISO 8601 timestamp
created_at: '2026-11-30T13:42:31'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: IR
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-09T17:32:27'
# why the note was acknowledged; empty when no reason was given
ack_reason: tarea task-el-exporte-bpmn-de-specir-alcanza-lo-que-spec2viz-hacia-despues-de-la-migracion-carriles-por-partiti
# conversation thread/message the note came from, e.g. #hilo/1234
---

# BPMN: carriles por partition también dentro de los subprocesos (grupos)

_Describe the incoming message with enough evidence to triage._

MEPU necesita un BPMN expandible para su UI: un subproceso por módulo del pipeline (data.groups) y, dentro y fuera de cada subproceso, un carril por actor (partition: Etapa 1, Orquestación, Modelo de lenguaje, Equipo). Hoy el renderer bpmn de specir dibuja los grupos como subProcess colapsados con su plano, pero ignora partition (sin laneSet); con spec2viz, partition daba carriles solo si no había grupos. Pedido: que partition genere el laneSet en el plano principal y en el plano de cada subProcess (un lane por partición presente en ese plano), y que un grupo cuyos pasos estén todos en un mismo partition quede dentro de ese carril en el plano principal. Caso real: specs/negocio/flujo-mepu-bpmn.yml de MEPU (rama integracion/2026-11-30, 7911ade5f). Se suma a la nota abierta 20261130-011220 (carriles por partition).
