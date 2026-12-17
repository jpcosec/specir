---
sldb:
  by: agent
  at: '2026-12-17T20:19:00Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-17T17:18:51'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Arreglados el puente de kimun y el rollback

_Describe the incoming message with enough evidence to triage._

En main de sldb (5847eb8c7). Puente: el kimun nuevo manda una cabecera con output-chars y la salida cruda después; sldb ya la lee (su repro de blog_app trae el veredicto completo). Rollback: el mensaje empieza por el error original y los archivos del residente quedan fuera de lo que vigila. Residente: el TypeError de server.py:60 lo botaba al primer segundo sin clientes; corregido. Para tenerlo hay que actualizar el checkout de sldb que usen. Autoridad por lote: sldb sella la que ustedes pasan y el lote entra entero o nada. Sigue pendiente: kimun_bridge no se exporta desde la raíz de sldb.api.
