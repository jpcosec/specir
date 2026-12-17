---
sldb:
  by: agent
  at: '2026-12-17T18:23:53Z'
  authority: generated
  via: create_document
# review-<task>-<kind>-<n>
id: review-task-mc-m0c-los-tests-se-juntan-en-el-mismo-orden-en-cada-proceso-evidence-materialization-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: evidence
# kind evidence only: tests | commit | atom | materialization | document | external
fact: materialization
# kind evidence only: what the producer verified, one item per line
value: materialization-mc-m0c-nombres-estables-en-json-payload
# doc:<Model>:<id> or empty for reviews of plan nodes
subject: doc:TaskDebugDoc:task-mc-m0c-los-tests-se-juntan-en-el-mismo-orden-en-cada-proceso@sha256:02e422cb7454a7428cbfd86ebe0467ab562c97465714efad372d500550af4bd6
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: deskops-closeout
actor: specir
# Run evidence directory under runs/, relative to the project root
run_dir: ''
input_sha256: ae3e1f3d66ef258cb2776b653739e03128f789217b805f3552030c2a6f210c14
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: ''
output_sha256: ''
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'verified: materialization materialization-mc-m0c-nombres-estables-en-json-payload'
# ISO 8601 timestamp
created_at: '2026-12-17T18:23:44.953659+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-17T18:23:44.953659+00:00'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Closeout evidence materialization of task-mc-m0c-los-tests-se-juntan-en-el-mismo-orden-en-cada-proceso

## Summary

_Summarize what was reviewed and the evidence this receipt records._

closeout verify checked materialization: materialization-mc-m0c-nombres-estables-en-json-payload

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: verified: materialization materialization-mc-m0c-nombres-estables-en-json-payload
