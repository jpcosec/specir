---
sldb:
  by: agent
  at: '2026-12-18T09:35:36Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse-bundle-2
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse@sha256:b5452aedd1447e5994d1ba2a758d482490f697ccd03d0e321d1a75573b446791
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse/context-review/task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse/bundle/0272e2b1c676589ffb9c9056f82622e4a049746cebb31ef41743bbec47800fb7/attempt-1
input_sha256: 0272e2b1c676589ffb9c9056f82622e4a049746cebb31ef41743bbec47800fb7
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: b5452aedd1447e5994d1ba2a758d482490f697ccd03d0e321d1a75573b446791
output_sha256: 5bfb9f8d452f94f499f257a6688c448cc4c5c3929ba64c45b497ad7858e2b5d6
# pending | accepted | rejected | incomplete
verdict: accepted
reason: '1: en nodes_for_files la rama por anclas (anchors_resolve que cubre el archivo
  y el nodo que nombra esa ancla) usa el campo anchors; la búsqueda por path:line
  queda como respaldo sobre description, sin fuente nueva. 2: manda la exención: todo
  nodo con hechos trae anchors. 3: la suite completa de specIR (python -m pytest -q
  -n 8 tests) se compara con el resultado de main del mismo día. 4: hoy pasa en main
  (112 passed con ella incluida, 2026-12-18). 5: test_dependency_invariants solo se
  ejecuta. 6: quien implementa lo lee en models/domain.py. 7: M2a ya está integrada
  en main; no hace falta depends_on. Las demás, en Aclaraciones.'
# ISO 8601 timestamp
created_at: '2026-12-18T09:34:50+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T09:35:19+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-mc-m2b-cada-nodo-extraido-nombra-sus-anclas-en-su-propio-campo-y-description-deja-de-guardarse

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: 1: en nodes_for_files la rama por anclas (anchors_resolve que cubre el archivo y el nodo que nombra esa ancla) usa el campo anchors; la búsqueda por path:line queda como respaldo sobre description, sin fuente nueva. 2: manda la exención: todo nodo con hechos trae anchors. 3: la suite completa de specIR (python -m pytest -q -n 8 tests) se compara con el resultado de main del mismo día. 4: hoy pasa en main (112 passed con ella incluida, 2026-12-18). 5: test_dependency_invariants solo se ejecuta. 6: quien implementa lo lee en models/domain.py. 7: M2a ya está integrada en main; no hace falta depends_on. Las demás, en Aclaraciones.; disposed_by deskops
