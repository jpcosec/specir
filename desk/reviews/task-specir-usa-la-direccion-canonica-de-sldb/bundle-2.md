---
sldb:
  by: agent
  at: '2026-12-18T02:10:28Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-specir-usa-la-direccion-canonica-de-sldb-bundle-2
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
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
run_dir: runs/subagents/20261218-000237/context-review/task-specir-usa-la-direccion-canonica-de-sldb/bundle/f656be8f1616f28515a9987e48d849a5e54469864de359a6a919da36374fd82a/attempt-1
input_sha256: f656be8f1616f28515a9987e48d849a5e54469864de359a6a919da36374fd82a
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 2325ab1f89dbe04df7d1780ffb5e39b9f5b931f6eb994d99181cb38c24fd3618
output_sha256: 14daaf36a14936da60f27c5d6dbabf4bb077a96aaf32ed819adb69ce1005c5ca
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'regla única: todo lo que se lee (argumento de persona o comparación por prefijo)
  pasa por normalize_address(...).model/.document, que acepta las dos formas; lo que
  se escribe, por format_address. El sldb válido es el instalado (/home/jp/wt/sldb-main
  7ebece743, que incluye 94ac26165). Los datos de src/specir/data, specir/ y skills
  se actualizan donde el grep los encuentre.'
# ISO 8601 timestamp
created_at: '2026-12-18T00:02:47Z'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T00:03:45Z'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Bundle review of task-specir-usa-la-direccion-canonica-de-sldb

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review; engine runtime-claude-haiku-revisor; evidence under runs/subagents/20261218-000237/context-review/task-specir-usa-la-direccion-canonica-de-sldb/bundle/f656be8f1616f28515a9987e48d849a5e54469864de359a6a919da36374fd82a/attempt-1.

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: regla única: todo lo que se lee (argumento de persona o comparación por prefijo) pasa por normalize_address(...).model/.document, que acepta las dos formas; lo que se escribe, por format_address. El sldb válido es el instalado (/home/jp/wt/sldb-main 7ebece743, que incluye 94ac26165). Los datos de src/specir/data, specir/ y skills se actualizan donde el grep los encuentre.
