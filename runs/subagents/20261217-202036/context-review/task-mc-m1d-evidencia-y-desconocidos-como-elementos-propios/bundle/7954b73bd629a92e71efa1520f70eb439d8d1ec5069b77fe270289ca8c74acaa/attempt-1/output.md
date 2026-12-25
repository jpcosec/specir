## REFORMULACION

- **Propósito:** que la evidencia de un hecho y lo que no se sabe sean elementos con identidad en el grafo de specIR, no campos de texto.
- **Resultado:** en `packages/specir/onto`, las clases `Evidence` y `Unknown` (subclases de `prov/Entity`), las relaciones `evidenced-by`, `unknown-about`, `unknown-status` y `resolved-by`, el esquema SKOS `UnknownStatus` (abierto/resuelto) y dos formas SHACL. En `packages/specir/cli`, el comando `specir unknowns`. En `tests/test_plugin.py`, un test nuevo. Luego, `refresh_manifests.py`.
- **Repo:** `../../kimun-plugins/kimun-plugin-specir`, editable directamente.
- **Límites:** no depende de REA ni migra los campos de texto existentes.

## AMBIGUEDADES

1. «Los campos propios de Evidence salen de la tabla de docs/modelo/rea.md (la entrega M1a)». La tabla no está en el input, y el Scope dice «Fuera: depender de REA». Obligaría a inventar los campos de `Evidence`. `rea.md` tampoco figura en `references`.
2. «Esquema SKOS specir.onto/UnknownStatus ... igual que SpecStatus de M1c». La definición de `SpecStatus` no se da. Obligaría a inventar la forma del esquema.
3. «un comando (def-command specir unknowns ...) copiado de capabilities». El comando `capabilities` no se da. Obligaría a inventar la sintaxis de `def-command` y de `d-q`.
4. «Las dos alternativas son formas con nombre, sin targetClass». El paso 6 usa `UnknownIsOpen` y `UnknownHasAnAnswer`, pero ningún paso define esos nombres ni su forma exacta.
5. «tests/test_kimun_plugin_suite.py de specIR». El Scope solo toca `tests/test_plugin.py` del plugin. No se dice en qué repo vive el archivo de suite ni qué contiene.
6. «En un test, kimun specir unknowns muestra un desconocido abierto y no muestra uno resuelto». No se indica qué store o fixture contiene esos desconocidos. El guardrail exige datos reales, así que obligaría a fabricarlos.

## DRY-RUN

Hipotéticamente, un ejecutor futuro:

- **Leería:** el TaskDoc, las pills (patrón del plugin, guardrails de pruebas, de estándares y anti-mock), `onto.clj`, `pkg.edn`, `cli.clj`, `tests/test_plugin.py` y `scripts/refresh_manifests.py`.
- **Cambiaría:** `onto.clj` (require de `vocab.prov`, clases, relaciones, esquema y formas), `pkg.edn` (requires), `cli.clj` (comando `unknowns`) y `tests/test_plugin.py` (test nuevo).
- **Dependencias:** M1a y M1c, de las que el input depende. Las resuelve un humano o una entrega previa.
- **Validaciones futuras** (sin ejecutar): los tres comandos de Validation, más `kimun doctor --format json` para la categoría `shapes`.

## FUTURO

- Decidir si la dependencia de REA (M1a) se mantiene o se elimina del encargo.
- Decidir qué fixture o store real contendrá el desconocido abierto y el resuelto.
- Tras el commit, registrar el sha como `repo-kimun-plugin-specir:<sha>` y crear el MaterializationContractDoc (`deskops add materialization`).
