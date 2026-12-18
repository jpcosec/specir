---
sldb:
  by: agent
  at: '2026-12-18T12:50:13Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun-preflight-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: preflight
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun@sha256:47945bc14d99a7af2634bee83aeb8408a712a4837bb8007d8f7e13022298b92e
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun/context-review/task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun/preflight/132cab3e4df00a9a281f48a4cae3965e41f2920b68ecac109dfaf71f9a30ea42/attempt-1
input_sha256: 132cab3e4df00a9a281f48a4cae3965e41f2920b68ecac109dfaf71f9a30ea42
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 47945bc14d99a7af2634bee83aeb8408a712a4837bb8007d8f7e13022298b92e
output_sha256: 133b68475812a5b1c690ea03bed26894e5162ad1040de5568831cf9fac63a70e
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: (1) La nota está en <destino>/desk/inbox/*.md; se elige la que
  contiene ''cerrada: <task-id>'' (la prueba de deskops la busca por glob). (2) Se
  crean los dos, pi y claude, con el mismo contenido, como fake_pi_env de deskops.
  (3) El nombre no se inventa: se lee de la propia nota, en la línea ''commit: repo-<name>:<sha>''
  (deskops usa el project_identity del origen, porque el desk temporal de specIR no
  registra el origen), y se pasa ese mismo <name> a --repo. (4) spec_notice es una
  clave del JSON que imprime closeout commit --format json, y ok está adentro: closed[''spec_notice''][''ok''].
  (5) El sha del cierre es closed[''commit''] de ese mismo JSON: el commit que hace
  closeout commit en el origen, aun con --no-run. (6) Un desajuste deja el test en
  fallo; el reporte lleva la nota real y la salida para acordarlo con deskops. (7)
  FAKE_PI es la única excepción a la pill, y está acotada: reemplaza al revisor LLM
  del ritual, que no es lo que se prueba; deskops, git y kimun son reales. (8) Skip
  de pytest cuando falta el binario de deskops o el de kimun, como test_migrate y
  test_closeout_notice; la pill prohíbe fingirlos, no saltar. (9) --project recibe
  la ruta del proyecto kimun temporal. (10) La validación de la tarea es ''python
  -m pytest -q tests/test_cap.py'', y tests/test_cap.py tiene ''def test_cap(): pass''.
  (11) spec.clj se arma igual que en el fixture world de tests/test_closeout_notice.py
  de specIR: se lee y se copia su armado.'
# ISO 8601 timestamp
created_at: '2026-12-18T12:48:37+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T12:50:00+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Preflight review of task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun

## Summary

_Summarize what was reviewed and the evidence this receipt records._

preflight review of task-mc-m6b-prueba-de-punta-a-punta-del-aviso-de-cierre-de-deskops-a-kimun

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: (1) La nota está en <destino>/desk/inbox/*.md; se elige la que contiene 'cerrada: <task-id>' (la prueba de deskops la busca por glob). (2) Se crean los dos, pi y claude, con el mismo contenido, como fake_pi_env de deskops. (3) El nombre no se inventa: se lee de la propia nota, en la línea 'commit: repo-<name>:<sha>' (deskops usa el project_identity del origen, porque el desk temporal de specIR no registra el origen), y se pasa ese mismo <name> a --repo. (4) spec_notice es una clave del JSON que imprime closeout commit --format json, y ok está adentro: closed['spec_notice']['ok']. (5) El sha del cierre es closed['commit'] de ese mismo JSON: el commit que hace closeout commit en el origen, aun con --no-run. (6) Un desajuste deja el test en fallo; el reporte lleva la nota real y la salida para acordarlo con deskops. (7) FAKE_PI es la única excepción a la pill, y está acotada: reemplaza al revisor LLM del ritual, que no es lo que se prueba; deskops, git y kimun son reales. (8) Skip de pytest cuando falta el binario de deskops o el de kimun, como test_migrate y test_closeout_notice; la pill prohíbe fingirlos, no saltar. (9) --project recibe la ruta del proyecto kimun temporal. (10) La validación de la tarea es 'python -m pytest -q tests/test_cap.py', y tests/test_cap.py tiene 'def test_cap(): pass'. (11) spec.clj se arma igual que en el fixture world de tests/test_closeout_notice.py de specIR: se lee y se copia su armado.; disposed_by deskops
