---
sldb:
  by: agent
  at: '2026-12-17T21:21:13Z'
  authority: generated
  via: create_document
# review-<task>-<kind>-<n>
id: review-task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado-evidence-tests-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: evidence
# kind evidence only: tests | commit | atom | materialization | document | external
fact: tests
# kind evidence only: what the producer verified, one item per line
value: tests/extract/test_control_check_playwright.py
# doc:<Model>:<id> or empty for reviews of plan nodes
subject: doc:TaskDebugDoc:task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado@sha256:9e28439761f0949abbb384f1a350f32b7b0f16cd9d1e241609155e712847aa57
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: deskops-closeout
actor: specir
# Run evidence directory under runs/, relative to the project root
run_dir: ''
input_sha256: 7ca7935f1019c77d4b40ef88abfab901332106871f89a32e89329c99dbb3cb5b
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: ''
output_sha256: ''
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'verified: tests tests/extract/test_control_check_playwright.py'
# ISO 8601 timestamp
created_at: '2026-12-17T21:21:12.639995+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-17T21:21:12.639995+00:00'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Closeout evidence tests of task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado

## Summary

_Summarize what was reviewed and the evidence this receipt records._

closeout verify checked tests: tests/extract/test_control_check_playwright.py

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: verified: tests tests/extract/test_control_check_playwright.py
