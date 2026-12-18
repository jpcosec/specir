---
sldb:
  by: agent
  at: '2026-12-18T12:19:01Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola-bundle-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola@sha256:7321caadfe4084837b5a84e093603705255018b6268dc23ce8798b64568d8f2f
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola/context-review/task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola/bundle/eafcf6e5ba01ed49ab8968c04b67f7af044727ff715bcfc452ecfad161a526ef/attempt-1
input_sha256: eafcf6e5ba01ed49ab8968c04b67f7af044727ff715bcfc452ecfad161a526ef
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 7321caadfe4084837b5a84e093603705255018b6268dc23ce8798b64568d8f2f
output_sha256: 59208a7fb8b5193817742df36d5fb07bf989b5159948fb38ac18802fb52df5dd
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: (1) onto.clj está en /home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto/src/specir/onto.clj;
  los nombres citados existen ahí. (2) Ids del blog, que son los nombres de archivo
  en tests/fixtures/blog-store/specir/extracted: handler-postviewset-publish, control-frontend-src-publishbutton-publishbutton-button-onclick,
  action-frontend-src-publishbutton-publishbutton-handlepublish, api-post-posts-id-publish,
  op-post-publish, policy-can-publish y table-posts. (3) La arista op-post-publish
  writes table-posts existe: edge-op-post-publish--writes--table-posts.md. (4) _store_workspace
  copia la fixture a tmp_path y la pone bajo git; las declaraciones van a esa copia,
  nunca a la fixture. (5) y (7) Formas de M4, las únicas que entran en el conjunto
  exacto: EntitySpecializesAnEntity, EntityHasOneParent, AttributeBelongsToOneEntity,
  NoDependencyOnADeprecatedPiece, PieceNotDeprecated, PieceDependsOnPieces, EnvironmentActivatesPieces,
  DataJobReadsTables, DataJobProducesTables, WriteReachesStoredData, IsADomainEntity,
  IsATable, GuidelineHasARule (y sus tres ramas), RuleNamesItsAction-* y RuleNamesItsTarget-*,
  TokenIsInTheScheme, TokenValueIsComplete, ComponentStylesWithTokens, ComponentIsUsed,
  LintRuleIsRunByALinter, LintRuleHasACode y LintRuleBacksAConstraint. Las demás son
  viejas: se listan en el reporte, sin afirmarlas. (6) Hallazgo esperado: cinco Violation
  y un Warning (ComponentIsUsed); el texto ''seis violaciones'' quiere decir seis
  hallazgos esperados. (8) Declaraciones inline, en el test, con declare add, sin
  archivo de fixture nuevo; la sintaxis está en test_linting_aspect y los demás tests
  de aspecto de tests/test_plugin.py. (9) piece-backend, constraint-complejidad y
  la Constraint de lint-sin-linter (constraint-otra) se declaran en el test; no existen
  en el store.'
# ISO 8601 timestamp
created_at: '2026-12-18T12:17:19+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T12:18:27+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-mc-m4z-cada-aspecto-de-m4-tiene-un-caso-del-blog-que-cumple-y-otro-que-viola

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: (1) onto.clj está en /home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto/src/specir/onto.clj; los nombres citados existen ahí. (2) Ids del blog, que son los nombres de archivo en tests/fixtures/blog-store/specir/extracted: handler-postviewset-publish, control-frontend-src-publishbutton-publishbutton-button-onclick, action-frontend-src-publishbutton-publishbutton-handlepublish, api-post-posts-id-publish, op-post-publish, policy-can-publish y table-posts. (3) La arista op-post-publish writes table-posts existe: edge-op-post-publish--writes--table-posts.md. (4) _store_workspace copia la fixture a tmp_path y la pone bajo git; las declaraciones van a esa copia, nunca a la fixture. (5) y (7) Formas de M4, las únicas que entran en el conjunto exacto: EntitySpecializesAnEntity, EntityHasOneParent, AttributeBelongsToOneEntity, NoDependencyOnADeprecatedPiece, PieceNotDeprecated, PieceDependsOnPieces, EnvironmentActivatesPieces, DataJobReadsTables, DataJobProducesTables, WriteReachesStoredData, IsADomainEntity, IsATable, GuidelineHasARule (y sus tres ramas), RuleNamesItsAction-* y RuleNamesItsTarget-*, TokenIsInTheScheme, TokenValueIsComplete, ComponentStylesWithTokens, ComponentIsUsed, LintRuleIsRunByALinter, LintRuleHasACode y LintRuleBacksAConstraint. Las demás son viejas: se listan en el reporte, sin afirmarlas. (6) Hallazgo esperado: cinco Violation y un Warning (ComponentIsUsed); el texto 'seis violaciones' quiere decir seis hallazgos esperados. (8) Declaraciones inline, en el test, con declare add, sin archivo de fixture nuevo; la sintaxis está en test_linting_aspect y los demás tests de aspecto de tests/test_plugin.py. (9) piece-backend, constraint-complejidad y la Constraint de lint-sin-linter (constraint-otra) se declaran en el test; no existen en el store.; disposed_by deskops
