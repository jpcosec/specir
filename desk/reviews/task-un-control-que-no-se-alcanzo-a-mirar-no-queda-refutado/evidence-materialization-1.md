---
sldb:
  by: agent
  at: '2026-12-17T21:21:15Z'
  authority: generated
  via: create_document
# review-<task>-<kind>-<n>
id: review-task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado-evidence-materialization-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: evidence
# kind evidence only: tests | commit | atom | materialization | document | external
fact: materialization
# kind evidence only: what the producer verified, one item per line
value: materialization-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado
# doc:<Model>:<id> or empty for reviews of plan nodes
subject: doc:TaskDebugDoc:task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado@sha256:9e28439761f0949abbb384f1a350f32b7b0f16cd9d1e241609155e712847aa57
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: deskops-closeout
actor: specir
# Run evidence directory under runs/, relative to the project root
run_dir: ''
input_sha256: ac763cd0c9291b10f078351dfc98b91c572d83c11372136ddae22ea93995331f
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: ''
output_sha256: ''
# pending | accepted | rejected | incomplete
verdict: rejected
reason: 'Changed file has no atom/materialization link and no routed follow-up reference.
  Accepted links: an atom declared in the task''s atoms or references whose provenance
  or text cites this path (or a directory containing it), a graph edge from the file
  to an atom, or a materialization whose target_identity is the file; a routed follow-up
  is a task:<id>, issue:<id> or desk/tasks|desk/drawer .md path in references.'
# ISO 8601 timestamp
created_at: '2026-12-17T21:21:12.639995+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-17T21:21:12.639995+00:00'
disposed_by: specir
# e.g. system:deskops
tags: []
---

# Closeout evidence materialization of task-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado

## Summary

_Summarize what was reviewed and the evidence this receipt records._

closeout verify checked materialization: materialization-un-control-que-no-se-alcanzo-a-mirar-no-queda-refutado

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict rejected: Changed file has no atom/materialization link and no routed follow-up reference. Accepted links: an atom declared in the task's atoms or references whose provenance or text cites this path (or a directory containing it), a graph edge from the file to an atom, or a materialization whose target_identity is the file; a routed follow-up is a task:<id>, issue:<id> or desk/tasks|desk/drawer .md path in references.
