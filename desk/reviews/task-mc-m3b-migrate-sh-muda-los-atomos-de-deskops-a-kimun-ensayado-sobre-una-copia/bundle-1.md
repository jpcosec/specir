---
sldb:
  by: agent
  at: '2026-12-18T05:28:25Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia-bundle-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia@sha256:2abc1ac9399e0589ccd95f447c38408536ef45f9791b959e5091a9bbc5dd7daa
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia/context-review/task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia/bundle/69d425fe67a67207c9081181530c774cb16f209d083d38d5f39c67926c04cd4d/attempt-1
input_sha256: 69d425fe67a67207c9081181530c774cb16f209d083d38d5f39c67926c04cd4d
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 2abc1ac9399e0589ccd95f447c38408536ef45f9791b959e5091a9bbc5dd7daa
output_sha256: 6b1a2d679c6e57d7a1acfbf7f12746608d568b3d277c26732e0003a86c8dc9c4
# pending | accepted | rejected | incomplete
verdict: accepted
reason: '1: ''no mudados'' son solo los que el script no pudo mudar (no encontrado
  o ilegible); los 15 de otro y no sé ya están fuera de los 147. 2: el campo grupo.
  3: fuera de los 162. 4: el archivo lleva el prefijo (atom-x.md); el término no.
  5: /home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto. 6:
  relativa a specIR.'
# ISO 8601 timestamp
created_at: '2026-12-18T05:28:00+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T05:28:18+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-mc-m3b-migrate-sh-muda-los-atomos-de-deskops-a-kimun-ensayado-sobre-una-copia

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: 1: 'no mudados' son solo los que el script no pudo mudar (no encontrado o ilegible); los 15 de otro y no sé ya están fuera de los 147. 2: el campo grupo. 3: fuera de los 162. 4: el archivo lleva el prefijo (atom-x.md); el término no. 5: /home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto. 6: relativa a specIR.; disposed_by deskops
