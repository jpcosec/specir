---
sldb:
  by: agent
  at: '2026-12-12T21:45:22Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: mepu_ocs_dev
# e.g., target_repo
target_project: IR
# ISO 8601 timestamp
created_at: '2026-12-09T16:44:26'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: specir
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T18:45:22'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Triaje 2026-12-12: pasa a task-los-exportes-d2-y-plantuml-respetan-la-contencion-de-boundary-los-colores-neutrales-de-style-kinds-y.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specir render: d2 duplica los miembros de un boundary y no colorea; plantuml no usa fill/stroke y falla con ids con guion

_Describe the incoming message with enough evidence to triage._

specir diagram render, spec type component con style.kinds y nodos boundary con contains (caso: specs/rediseno/lazo-homologacion-hoy.yml del repo mepu, 09-12-2026). Tres faltas al exportar a otros motores: (1) --renderer d2: cada miembro de un boundary sale dos veces, una dentro del contenedor con el id como texto (ZONA_afuera.F_MP: "F_MP") y otra suelta con su label (F_MP: "Mercado Público…"); las flechas van a la suelta, así que las zonas quedan como cajas aparte del flujo. Además d2 no emite ningún color de style.kinds. (2) --renderer plantuml: solo toma colores de style.kinds.<kind>.plantuml {background, border, font}, no de las claves neutrales fill/stroke que sí usa mermaid; y aun con la clave plantuml emite skinparam component<<kind>> BackgroundColor … pero el PNG y el SVG salen grises (plantuml del sistema). (3) --renderer plantuml falla con ids que llevan guion (ZONA-afuera): 'Error line 17'; mermaid los acepta. Pedido: que d2 y plantuml respeten contención y style.kinds neutral igual que mermaid, o que sldb notations validate avise que el id con guion no es exportable.
