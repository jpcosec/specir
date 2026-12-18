---
sldb:
  by: agent
  at: '2026-12-18T13:07:42Z'
  authority: generated
  via: save_document_payload
# review-<task>-<kind>-<n>
id: review-task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora-preflight-1
# preflight | bundle | reproduction | goldens | owner | node | doc | evidence
kind: preflight
# kind evidence only: tests | commit | atom | materialization | document | external
fact: ''
# kind evidence only: what the producer verified, one item per line
value: ''
# doc:st/<Model>/<id> or empty for reviews of plan nodes
subject: doc:st/TaskCodeDoc/task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora@sha256:56f1277c17246ef1526983efaa5643dce9b4bc5efcf47f04bb0968a2f9823d42
# <plan>/dag.yaml#node:<ID>; empty when subject names a document
subject_ref: ''
# RuntimeProfileDoc name or "human"
engine: runtime-claude-haiku-reviewer
actor: deskops
# Run evidence directory under runs/, relative to the project root
run_dir: runs/subagents/review-task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora/context-review/task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora/preflight/686cd1e985cb2b2d371994a6963a0429093ca36d0963e45aa3b49473065071dc/attempt-1
input_sha256: 686cd1e985cb2b2d371994a6963a0429093ca36d0963e45aa3b49473065071dc
# preflight/bundle: SHA-256 of the input with the TaskDoc replaced by its __contract__ digest
contract_sha256: 56f1277c17246ef1526983efaa5643dce9b4bc5efcf47f04bb0968a2f9823d42
output_sha256: 8496324bde045c3c6408f26dfb9ff3bbc67d007bf6a063286ccc4ee8c19d244c
# pending | accepted | rejected | incomplete
verdict: accepted
reason: 'Respuestas: (1) Orden de la ruta del plugin: primero el lock del proyecto
  (kimun.lock.edn, un vector de mapas {:id specir/onto :path "..."}, que se lee como
  en migrate.sh), después KIMUN_PLUGIN_SPECIR y después <SPECIR_WORKSPACE>/../kimun-plugins/kimun-plugin-specir/packages/specir,
  con SPECIR_WORKSPACE=/home/jp/proyectos/SLDB_1 (como test_migrate). Si ninguna existe,
  error claro, sin seguir. (2) Crear el archivo: se copia exactamente preparar_archivo
  de scripts/migrate.sh, que ya crea el ns con kimun; borrar el archivo viejo antes
  de regenerarlo está permitido, porque es un archivo generado. Lo prohibido es editar
  a mano su contenido. (3) No escribible = lo que main_spec de migrate.sh deja pendiente:
  sujeto u objeto que no es término, o relación sin ''/''. Report es un dataclass
  con read (int), declared (int), pending (lista de (forma o json, motivo)) y path.
  (4) Prefijos: la función prefijos() de migrate.sh, que los saca de las propias proposiciones
  leídas; más vocab.prov, vocab.rdf y vocab.dcterms para la pasada. (5) Si --commit
  se da, gana. Si no, git rev-parse HEAD del directorio del store. Si el store no
  está bajo git y no hay --commit, error claro. (6) repo = el nombre de la carpeta
  del store (Path(store).name). (7) La pasada misma no lleva wasGeneratedBy. (8) El
  repo temporal se inicializa con git init y commit con -c user.email=specir@example.invalid
  -c user.name=specir, como _commit en las pruebas del plugin.'
# ISO 8601 timestamp
created_at: '2026-12-18T13:05:56+00:00'
# ISO 8601 timestamp, empty while pending
disposed_at: '2026-12-18T13:07:27+00:00'
disposed_by: deskops
# e.g. system:deskops
tags: []
---

# Preflight review of task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora

## Summary

_Summarize what was reviewed and the evidence this receipt records._

preflight review of task-mc-m2c-1-lo-extraido-queda-como-declaraciones-de-kimun-en-un-archivo-que-git-ignora

## Disposition

_Record the verdict rationale and who disposed of the review._

Verdict accepted: Respuestas: (1) Orden de la ruta del plugin: primero el lock del proyecto (kimun.lock.edn, un vector de mapas {:id specir/onto :path "..."}, que se lee como en migrate.sh), después KIMUN_PLUGIN_SPECIR y después <SPECIR_WORKSPACE>/../kimun-plugins/kimun-plugin-specir/packages/specir, con SPECIR_WORKSPACE=/home/jp/proyectos/SLDB_1 (como test_migrate). Si ninguna existe, error claro, sin seguir. (2) Crear el archivo: se copia exactamente preparar_archivo de scripts/migrate.sh, que ya crea el ns con kimun; borrar el archivo viejo antes de regenerarlo está permitido, porque es un archivo generado. Lo prohibido es editar a mano su contenido. (3) No escribible = lo que main_spec de migrate.sh deja pendiente: sujeto u objeto que no es término, o relación sin '/'. Report es un dataclass con read (int), declared (int), pending (lista de (forma o json, motivo)) y path. (4) Prefijos: la función prefijos() de migrate.sh, que los saca de las propias proposiciones leídas; más vocab.prov, vocab.rdf y vocab.dcterms para la pasada. (5) Si --commit se da, gana. Si no, git rev-parse HEAD del directorio del store. Si el store no está bajo git y no hay --commit, error claro. (6) repo = el nombre de la carpeta del store (Path(store).name). (7) La pasada misma no lleva wasGeneratedBy. (8) El repo temporal se inicializa con git init y commit con -c user.email=specir@example.invalid -c user.name=specir, como _commit en las pruebas del plugin.; disposed_by deskops
