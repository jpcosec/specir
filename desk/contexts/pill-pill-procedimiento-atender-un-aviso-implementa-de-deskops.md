---
sldb:
  by: agent
  at: '2026-12-18T08:48:04Z'
  authority: generated
  via: save_document_payload
# pill-xxx
id: pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops
status: active
summary: 'Qué hacer con una nota ''implementa: <id>'' que deskops deja en el inbox
  de specIR al cerrar una tarea.'
# e.g., language:python, library:pydantic
tags:
- topic:modelo-coherente
pointers:
- doc:TaskAggregateDoc:task-mc-m6-aviso-de-deskops-a-specir
# the work it belongs to (task id or drawer plan) and how it ends: code, atom or delete
work: desk/drawer/plans/modelo-coherente/README.md
exit: delete
---

# pill-procedimiento atender un aviso implementa de deskops

## What

_Define the context or guardrail this pill carries._

El procedimiento con que specIR atiende el aviso de M6: comprobar si cada elemento nombrado cumple la forma de verificarse de su clase y, si cumple, pasarlo a implementado.

## Why

_Explain why this context matters for safe execution._

El contrato acordado con deskops (task-mc-m6-aviso-de-deskops-a-specir, references) deja la comprobación del lado de specIR, y la hace el motor de kimun: no hay código nuestro que la repita.

## When

_Describe when an agent should apply this pill._

Al triar el inbox de specIR y encontrar una nota con título 'implementa: <id>'.

## Where

_Name the files, surfaces, or scope this pill applies to._

En el proyecto de kimun que tiene el spec del sistema que implementa la tarea; el binario es /home/jp/proyectos/kimun/bin/kimun con KIMUN_NO_RESIDENT=1.

## How

_Describe the correct way to apply this guidance._

1. Por cada elemento de la nota: kimun declare anchors --since <verified-at anterior del elemento, o el sha de la nota si no tiene> --format json; si alguna de sus anclas (other-ref = el id) da mutated o missing, no se avanza y se salta al paso 5. 2. Escribir (s/verified-at <id> "<sha de la nota>") y correr kimun next <id> --advance --event implement. 3. kimun doctor --format json y buscar en sus findings un code shapes/Violation cuyo doc sea el id. Las formas de M1f solo miran elementos implementados, por eso el doctor va después de avanzar. 4. Si hay violación: kimun next <id> --advance --event reopen, que lo devuelve a por-implementar y deja el intento en la historia. 5. Si no quedó implementado: contestar a deskops con deskops message send --to deskops --kind alert, nombrando la tarea, el elemento y lo que falló, tal cual lo dijo kimun. 6. deskops message ack de la nota, con el resultado como motivo. Cuando kimun tenga la guarda pedida en su inbox (nota 20261217-204624), los pasos 3 y 4 se reemplazan por la negativa de kimun next.

## How Not

_Describe the shortcut or failure mode to avoid._

No marcar implementado a mano escribiendo spec-status, ni repetir en Datalog o en Python lo que exigen las formas SHACL. No deshacer el cierre de la tarea en deskops si la comprobación falla: se contesta y se deja abierto el elemento.
