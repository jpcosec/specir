---
sldb:
  by: agent
  at: '2026-12-17T18:05:33Z'
  authority: generated
  via: create_document
# review-<task>-<kind>-<n>
id: review-task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo-evidence-materialization-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: evidence
# kind evidence only: tests | commit | atom | materialization | document | external
fact: materialization
# kind evidence only: what the producer verified, one item per line
value: materialization-mc-m0a-test-de-modelos-de-interfaz-carga-solo
# doc:<Model>:<id> or empty for reviews of plan nodes
subject: doc:TaskDebugDoc:task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo@sha256:2c6194f21d9a0acacbf305cfda82c754ef6866382ffeb01086309b8e933d7686
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: deskops-closeout
actor: specir
# Run evidence directory under runs/, relative to the project root
run_dir: ''
input_sha256: 450c689f95bb5a4dab65ac2a3b6be73cba5194f125a75b4b413c69d409d2f20e
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: ''
output_sha256: ''
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'verified: materialization materialization-mc-m0a-test-de-modelos-de-interfaz-carga-solo'
# ISO 8601 timestamp
created_at: '2026-12-17T18:05:24.871838+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-17T18:05:24.871838+00:00'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Closeout evidence materialization of task-mc-m0a-el-test-de-modelos-de-interfaz-carga-solo

## Summary

_Summarize what was reviewed and the evidence this receipt records._

closeout verify checked materialization: materialization-mc-m0a-test-de-modelos-de-interfaz-carga-solo

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: verified: materialization materialization-mc-m0a-test-de-modelos-de-interfaz-carga-solo
