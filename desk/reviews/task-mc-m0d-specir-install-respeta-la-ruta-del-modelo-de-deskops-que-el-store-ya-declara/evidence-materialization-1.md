---
sldb:
  by: agent
  at: '2026-12-17T18:46:22Z'
  authority: generated
  via: create_document
# review-<task>-<kind>-<n>
id: review-task-mc-m0d-specir-install-respeta-la-ruta-del-modelo-de-deskops-que-el-store-ya-declara-evidence-materialization-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: evidence
# kind evidence only: tests | commit | atom | materialization | document | external
fact: materialization
# kind evidence only: what the producer verified, one item per line
value: 'materialization-capability-doc-src-specir-install-py

  materialization-mc-m0d-install-respeta-la-ruta-declarada

  materialization-specir-install-command'
# doc:<Model>:<id> or empty for reviews of plan nodes
subject: doc:TaskDebugDoc:task-mc-m0d-specir-install-respeta-la-ruta-del-modelo-de-deskops-que-el-store-ya-declara@sha256:e1c253e20de4f3d8d39e59693e6cb6f1355d3a9802e0f2967c4e108299cd4480
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: deskops-closeout
actor: specir
# Run evidence directory under runs/, relative to the project root
run_dir: ''
input_sha256: 77cb937b8b549412b6ad532edb0eb4969d94d9db16ba4d9dc5682fab47b20218
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: ''
output_sha256: ''
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'verified: materialization materialization-capability-doc-src-specir-install-py

  materialization-mc-m0d-install-respeta-la-ruta-declarada

  materialization-specir-install-command'
# ISO 8601 timestamp
created_at: '2026-12-17T18:46:13.718365+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-17T18:46:13.718365+00:00'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Closeout evidence materialization of task-mc-m0d-specir-install-respeta-la-ruta-del-modelo-de-deskops-que-el-store-ya-declara

## Summary

_Summarize what was reviewed and the evidence this receipt records._

closeout verify checked materialization: materialization-capability-doc-src-specir-install-py, materialization-mc-m0d-install-respeta-la-ruta-declarada, materialization-specir-install-command

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: verified: materialization materialization-capability-doc-src-specir-install-py
materialization-mc-m0d-install-respeta-la-ruta-declarada
materialization-specir-install-command
