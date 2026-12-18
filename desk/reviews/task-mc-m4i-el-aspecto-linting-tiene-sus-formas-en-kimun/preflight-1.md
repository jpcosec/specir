---
sldb:
  by: agent
  at: '2026-12-18T12:05:19Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun-preflight-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: preflight
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun@sha256:e75f1648d7b8a3ca58ff84b1882c811362a2de2b6a7f259c2a28e08b9e786382
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun/context-review/task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun/preflight/7fe67504c4fc036c0d434feb75bf9d5645ee5071017f0e6a2d38e6ef5ee64091/attempt-1
input_sha256: 7fe67504c4fc036c0d434feb75bf9d5645ee5071017f0e6a2d38e6ef5ee64091
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: e75f1648d7b8a3ca58ff84b1882c811362a2de2b6a7f259c2a28e08b9e786382
output_sha256: 89bb410d506f3075cd2d58633a99318ca9710ed5bd0aac4acd373e122c82d44a
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: (1) dcterms/conformsTo en LintRule es opcional en esta micro:
  no lleva forma; el comentario de la clase lo menciona como la forma de citar la
  norma. (2) checked-by-rule no tiene rango ni sh/class en onto.clj (es una relation
  {:kind :object}); basta con que una Constraint la use hacia una LintRule. No se
  cambia. Se le agrega al comentario de la relación que la regla puede ser una forma
  SHACL o una LintRule. (3) Piece, PolicyGovernsSomething, el :requires con dcterms
  y scripts/refresh_manifests.py existen en /home/jp/proyectos/kimun-plugins/kimun-plugin-specir
  y se leen ahí. decisiones.md está en /home/jp/proyectos/SLDB_1/specir/desk/drawer/plans/modelo-coherente/.
  (4) La pill de literales inline no aplica: los casos son declaraciones que las formas
  validan, y se afirman los hallazgos de kimun por nombre de forma, como en M4b a
  M4h. (5) No hace falta ubicar las formas viejas: el test filtra los hallazgos por
  los tres nombres nuevos y descarta el resto. (6) Si un test existente avisa por
  una forma nueva, se agrega a sus declaraciones lo que la forma pide (run-by, identifier
  o la Constraint que la nombra), sin tocar sus aserciones, y se reporta. (7) test_policies_and_business_aspect
  existe en tests/test_plugin.py del plugin; su filtro es la referencia.'
# ISO 8601 timestamp
created_at: '2026-12-18T12:03:48+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T12:05:06+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Preflight review of task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun

## Summary

_Summarize what was reviewed and the evidence this receipt records._

preflight review of task-mc-m4i-el-aspecto-linting-tiene-sus-formas-en-kimun

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: (1) dcterms/conformsTo en LintRule es opcional en esta micro: no lleva forma; el comentario de la clase lo menciona como la forma de citar la norma. (2) checked-by-rule no tiene rango ni sh/class en onto.clj (es una relation {:kind :object}); basta con que una Constraint la use hacia una LintRule. No se cambia. Se le agrega al comentario de la relación que la regla puede ser una forma SHACL o una LintRule. (3) Piece, PolicyGovernsSomething, el :requires con dcterms y scripts/refresh_manifests.py existen en /home/jp/proyectos/kimun-plugins/kimun-plugin-specir y se leen ahí. decisiones.md está en /home/jp/proyectos/SLDB_1/specir/desk/drawer/plans/modelo-coherente/. (4) La pill de literales inline no aplica: los casos son declaraciones que las formas validan, y se afirman los hallazgos de kimun por nombre de forma, como en M4b a M4h. (5) No hace falta ubicar las formas viejas: el test filtra los hallazgos por los tres nombres nuevos y descarta el resto. (6) Si un test existente avisa por una forma nueva, se agrega a sus declaraciones lo que la forma pide (run-by, identifier o la Constraint que la nombra), sin tocar sus aserciones, y se reporta. (7) test_policies_and_business_aspect existe en tests/test_plugin.py del plugin; su filtro es la referencia.; disposed_by deskops
