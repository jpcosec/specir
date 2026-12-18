---
sldb:
  by: agent
  at: '2026-12-18T03:18:56Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10-bundle-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10@sha256:1cbae8902e173311ddb1f2a9a83c6334b0a01b8001bd6febb7511087c6170fa3
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10/context-review/task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10/bundle/107d89b5796fd56c09e5105be20ea9b4cb41b093ca80f740d50c12a93a57e610/attempt-1
input_sha256: 107d89b5796fd56c09e5105be20ea9b4cb41b093ca80f740d50c12a93a57e610
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 1cbae8902e173311ddb1f2a9a83c6334b0a01b8001bd6febb7511087c6170fa3
output_sha256: 5c955d8becbb7c252e7a8e4524e7ae216cf71b397fd8bfb227881cba51ac914b
# pending | accepted | rejected | incomplete
verdict: accepted
reason: '1: un test fuera de esas carpetas que espera Modelo:nombre en lo que specIR
  escribe entra al alcance. 2-3: canónico = sldb devuelve st/Modelo/nombre en ese
  campo; si es mixto, el campo queda en Modelo:nombre y se anota. 4: el informe es
  una lista de archivo:línea con la salida de sldb. 5: install.py siembra documentos
  en el store, así que cuenta. AD10 está en sldb main (678f5093e) y en el sldb instalado.'
# ISO 8601 timestamp
created_at: '2026-12-18T03:18:32+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T03:18:49+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-specir-escribe-la-direccion-canonica-cuando-sldb-la-acepta-ad10

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: 1: un test fuera de esas carpetas que espera Modelo:nombre en lo que specIR escribe entra al alcance. 2-3: canónico = sldb devuelve st/Modelo/nombre en ese campo; si es mixto, el campo queda en Modelo:nombre y se anota. 4: el informe es una lista de archivo:línea con la salida de sldb. 5: install.py siembra documentos en el store, así que cuenta. AD10 está en sldb main (678f5093e) y en el sldb instalado.; disposed_by deskops
