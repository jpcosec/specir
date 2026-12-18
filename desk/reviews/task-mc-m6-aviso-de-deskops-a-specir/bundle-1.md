---
sldb:
  by: agent
  at: '2026-12-18T12:59:25Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m6-aviso-de-deskops-a-specir-bundle-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskAggregateDoc/task-mc-m6-aviso-de-deskops-a-specir@sha256:76fff9aba2770bc18b109b385dba598fe54b4f17fbe7aa0298cdc2b7abd1621f
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m6-aviso-de-deskops-a-specir/context-review/task-mc-m6-aviso-de-deskops-a-specir/bundle/a45f1a0a5ec51df51e8d04fe166caf373f14ab0065e536826b31042fec6023d6/attempt-1
input_sha256: a45f1a0a5ec51df51e8d04fe166caf373f14ab0065e536826b31042fec6023d6
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 76fff9aba2770bc18b109b385dba598fe54b4f17fbe7aa0298cdc2b7abd1621f
output_sha256: e7309583ca5fedf26ae5f3b3437c16fc17137234d44ce8a01b8038cf5bd69ff0
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Macro de M6: sus dos micros (M6a, M6b) están integradas y cerradas; la validación
  es la prueba de punta a punta de M6b.'
# ISO 8601 timestamp
created_at: '2026-12-18T12:58:40+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T12:59:02+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-mc-m6-aviso-de-deskops-a-specir

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-mc-m6-aviso-de-deskops-a-specir

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Macro de M6: sus dos micros (M6a, M6b) están integradas y cerradas; la validación es la prueba de punta a punta de M6b.; disposed_by deskops
