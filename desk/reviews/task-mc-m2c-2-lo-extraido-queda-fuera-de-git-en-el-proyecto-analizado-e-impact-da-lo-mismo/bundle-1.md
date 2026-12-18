---
sldb:
  by: agent
  at: '2026-12-18T13:23:43Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo-bundle-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: bundle
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo@sha256:d11fd94951a90b728a0aac08f8eec489ed9638d68d640461318efa83b5b21f1d
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo/context-review/task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo/bundle/e0e7b37f40ade1999c6d96e79919a78ded6a4ec07346a4a00e74f35983eee69f/attempt-1
input_sha256: e0e7b37f40ade1999c6d96e79919a78ded6a4ec07346a4a00e74f35983eee69f
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: d11fd94951a90b728a0aac08f8eec489ed9638d68d640461318efa83b5b21f1d
output_sha256: 299bf8b34b3bb1f17c70f3dac863ae0e1631fef03ddb2371dd58d21ef44abfc7
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: (1) Git: git rev-parse --show-toplevel desde la raíz del proyecto
  (la carpeta que tiene el .sldb). Las rutas del .gitignore se escriben en el .gitignore
  de esa misma carpeta (la del .sldb), relativas a ella. Si esa carpeta no está dentro
  de un repo, no se hace nada. (2) Las pruebas que podrían depender del respaldo son
  las que encuentra grep -rn description en tests/extract y tests/test_impact_reaches_work_documents.py.
  Se corrige la prueba para que lea anchors; los fixtures no se tocan. (3) Fixture:
  tests/fixtures/blog_app (el blog). (4) Se compara work_documents_for_files, que
  es lo que expone specir impact por la CLI. (5) La línea base de la suite es la que
  da main al empezar, y se corre en el worktree antes de cambiar nada (se reporta
  esa línea). (6) La suite completa es un requisito de Done When aunque no esté en
  Validation; se corre una vez al final. (7) test_extract_python_cli.py entra en el
  alcance: se puede corregir si dependía del respaldo. (8) La línea base de ''lo mismo''
  es la copia idéntica sin .gitignore: equivale a lo extraído versionado, porque los
  mismos archivos quedan en disco.'
# ISO 8601 timestamp
created_at: '2026-12-18T13:22:16+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T13:23:25+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Bundle review of task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo

## Summary

_Summarize what was reviewed and the evidence this receipt records._

bundle review of task-mc-m2c-2-lo-extraido-queda-fuera-de-git-en-el-proyecto-analizado-e-impact-da-lo-mismo

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: (1) Git: git rev-parse --show-toplevel desde la raíz del proyecto (la carpeta que tiene el .sldb). Las rutas del .gitignore se escriben en el .gitignore de esa misma carpeta (la del .sldb), relativas a ella. Si esa carpeta no está dentro de un repo, no se hace nada. (2) Las pruebas que podrían depender del respaldo son las que encuentra grep -rn description en tests/extract y tests/test_impact_reaches_work_documents.py. Se corrige la prueba para que lea anchors; los fixtures no se tocan. (3) Fixture: tests/fixtures/blog_app (el blog). (4) Se compara work_documents_for_files, que es lo que expone specir impact por la CLI. (5) La línea base de la suite es la que da main al empezar, y se corre en el worktree antes de cambiar nada (se reporta esa línea). (6) La suite completa es un requisito de Done When aunque no esté en Validation; se corre una vez al final. (7) test_extract_python_cli.py entra en el alcance: se puede corregir si dependía del respaldo. (8) La línea base de 'lo mismo' es la copia idéntica sin .gitignore: equivale a lo extraído versionado, porque los mismos archivos quedan en disco.; disposed_by deskops
