---
sldb:
  by: agent
  at: '2026-12-18T11:20:19Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun-preflight-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: preflight
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun@sha256:8a3060bc380afb8764aae898c8f876029a6cd7de19dc552284631e8593d46f9b
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun/context-review/task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun/preflight/b467761d4f80b839854b777755280963245515ca2fa067a2d09d651e520faf9f/attempt-1
input_sha256: b467761d4f80b839854b777755280963245515ca2fa067a2d09d651e520faf9f
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 8a3060bc380afb8764aae898c8f876029a6cd7de19dc552284631e8593d46f9b
output_sha256: ad194d5689aa9b38bc05912595542eb24d5b05d8317fad839b88e0fb37c9d558
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: (a) Primero se prueba sh/targetObjectsOf. Si kimun no lo acepta:
  en Guideline, tres sh/property (paths odrl/permission, odrl/prohibition, odrl/obligation),
  cada una con sh/node specir.onto/RuleIsComplete; RuleIsComplete lleva las propiedades
  odrl/action (minCount 1, Violation) y odrl/target (minCount 1, Warning). Se reporta.
  (b) Si un target no admite varias relaciones, son tres formas por chequeo, con sufijo
  de relación: RuleNamesItsAction-Permission, -Prohibition, -Obligation (lo mismo
  para Target); el test filtra por prefijo. (c) Todas las formas con nombre, incluidas
  las internas del sh/or, van en :provides :shapes. (d) La DomainOperation del caso
  se declara en el propio test: op-guardar (rdf/type specir.onto/DomainOperation).
  (e) rule-pron: odrl/action specir.onto/depender, odrl/target piece-pron (rdf/type
  specir.onto/Piece). (f) test_policies_and_business_aspect es nuevo. test_architecture_aspect,
  test_domain_and_inheritance_aspect y test_each_knowledge_group_has_its_class existen
  en tests/test_plugin.py del plugin (/home/jp/proyectos/kimun-plugins/kimun-plugin-specir);
  ''knowledge'' en -k es este último. (g) refresh_manifests.py solo reescribe el :sha256
  del pkg.edn; no toca lo editado a mano.'
# ISO 8601 timestamp
created_at: '2026-12-18T11:19:09+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T11:20:11+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Preflight review of task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun

## Summary

_Summarize what was reviewed and the evidence this receipt records._

preflight review of task-mc-m4f-el-aspecto-politicas-y-negocio-tiene-sus-formas-en-kimun

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: (a) Primero se prueba sh/targetObjectsOf. Si kimun no lo acepta: en Guideline, tres sh/property (paths odrl/permission, odrl/prohibition, odrl/obligation), cada una con sh/node specir.onto/RuleIsComplete; RuleIsComplete lleva las propiedades odrl/action (minCount 1, Violation) y odrl/target (minCount 1, Warning). Se reporta. (b) Si un target no admite varias relaciones, son tres formas por chequeo, con sufijo de relación: RuleNamesItsAction-Permission, -Prohibition, -Obligation (lo mismo para Target); el test filtra por prefijo. (c) Todas las formas con nombre, incluidas las internas del sh/or, van en :provides :shapes. (d) La DomainOperation del caso se declara en el propio test: op-guardar (rdf/type specir.onto/DomainOperation). (e) rule-pron: odrl/action specir.onto/depender, odrl/target piece-pron (rdf/type specir.onto/Piece). (f) test_policies_and_business_aspect es nuevo. test_architecture_aspect, test_domain_and_inheritance_aspect y test_each_knowledge_group_has_its_class existen en tests/test_plugin.py del plugin (/home/jp/proyectos/kimun-plugins/kimun-plugin-specir); 'knowledge' en -k es este último. (g) refresh_manifests.py solo reescribe el :sha256 del pkg.edn; no toca lo editado a mano.; disposed_by deskops
