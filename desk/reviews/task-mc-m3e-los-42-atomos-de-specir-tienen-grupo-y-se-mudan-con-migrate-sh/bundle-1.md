---
sldb:
  by: agent
  at: '2026-12-18T06:41:19Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh-bundle-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh@sha256:ec348d7c08c6acfb0195fe5987a6383c5e4480498fd2f9769b263a116ea1c200
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh/context-review/task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh/bundle/610bdb9d82bb0e877a4fba42f3cf64ae6d655acc417ff782e1592c854b65759c/attempt-1
input_sha256: 610bdb9d82bb0e877a4fba42f3cf64ae6d655acc417ff782e1592c854b65759c
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: ec348d7c08c6acfb0195fe5987a6383c5e4480498fd2f9769b263a116ea1c200
output_sha256: 0de7e83d63219db0da5159814081198cedc19d15cc7763924c05eca52c347e0e
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: la opción checkout es el checkout de origen y la opción origen
  solo nombra el prefijo (specIR usa origen specir). otro y no sé no se mudan, igual
  que en M3b. retirados_desde_el_inventario queda vacía si no hay. En un choque se
  conserva lo que entró primero (deskops). El conteo de specIR sale del yaml clasificado.
  El inventario y decisiones.md se leen en sus rutas absolutas. Lo dudoso va con segundo_grupo
  y duda.'
# ISO 8601 timestamp
created_at: '2026-12-18T06:39:38+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T06:41:11+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: la opción checkout es el checkout de origen y la opción origen solo nombra el prefijo (specIR usa origen specir). otro y no sé no se mudan, igual que en M3b. retirados_desde_el_inventario queda vacía si no hay. En un choque se conserva lo que entró primero (deskops). El conteo de specIR sale del yaml clasificado. El inventario y decisiones.md se leen en sus rutas absolutas. Lo dudoso va con segundo_grupo y duda.; disposed_by deskops
