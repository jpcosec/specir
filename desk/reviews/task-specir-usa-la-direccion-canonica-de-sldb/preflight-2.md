---
sldb:
  by: agent
  at: '2026-12-18T02:10:31Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-specir-usa-la-direccion-canonica-de-sldb-preflight-2
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: preflight
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-specir-usa-la-direccion-canonica-de-sldb@sha256:5766f1149f10091e5159ca9833d0b268fd02931bcabcf9aea30e19aa8bbd8f55
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-revisor
actor: specir
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/20261218-000202/context-review/task-specir-usa-la-direccion-canonica-de-sldb/preflight/d01c6b5ac20d313e91f1f82ebbd506d6098d515913c576f14154377ca724f3d3/attempt-1
input_sha256: d01c6b5ac20d313e91f1f82ebbd506d6098d515913c576f14154377ca724f3d3
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: d9b3b5a8b0b2e90d43e52fd6a1fbae0bc7ab86e1e3015d5e39ef33a476f1981d
output_sha256: 3c8ef04c2aa1341f1977005ee0e8d6b0479563b128a6f72cbbe44c0bce630c3d
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'regla única: todo lo que se lee (argumento de persona o comparación por prefijo)
  pasa por normalize_address(...).model/.document, que acepta las dos formas; lo que
  se escribe, por format_address. El sldb válido es el instalado (/home/jp/wt/sldb-main
  7ebece743, que incluye 94ac26165). Los datos de src/specir/data, specir/ y skills
  se actualizan donde el grep los encuentre.'
# ISO 8601 timestamp
created_at: '2026-12-18T00:02:23Z'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T00:03:10Z'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Preflight review of task-specir-usa-la-direccion-canonica-de-sldb

## Summary

_Summarize what was reviewed and the evidence this receipt records._

preflight review; engine runtime-claude-haiku-revisor; evidence under runs/subagents/20261218-000202/context-review/task-specir-usa-la-direccion-canonica-de-sldb/preflight/d01c6b5ac20d313e91f1f82ebbd506d6098d515913c576f14154377ca724f3d3/attempt-1.

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: regla única: todo lo que se lee (argumento de persona o comparación por prefijo) pasa por normalize_address(...).model/.document, que acepta las dos formas; lo que se escribe, por format_address. El sldb válido es el instalado (/home/jp/wt/sldb-main 7ebece743, que incluye 94ac26165). Los datos de src/specir/data, specir/ y skills se actualizan donde el grep los encuentre.
