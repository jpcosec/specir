## REFORMULACION

- **Propósito:** que la ontología de `kimun-plugin-specir` diga qué es una arquitectura bien formada, usando formas SHACL nuevas y un comentario sobre piezas archivadas en `Piece`.
- **Resultado:** en `onto.clj`, las formas `NoDependencyOnADeprecatedPiece` (con `PieceNotDeprecated`), `PieceDependsOnPieces` y `EnvironmentActivatesPieces`. En `tests/test_plugin.py`, un caso que cumple y otro que viola cada forma. Manifiestos regenerados y `pkg check --lean` en ok.
- **Repo:** `kimun-plugin-specir` (`packages/specir/onto/src/specir/onto.clj`, `tests/test_plugin.py`, manifiestos). Fuera: retirar la regla de sldb (M7), el extractor de dependencias y los demás aspectos.
- **Límites:** no modificar `test_spec_verdict_over_an_sldb_store`.

## AMBIGUEDADES

1. "tests/test_plugin.py, test_architecture_aspect, armado como test_domain_and_inheritance_aspect". No queda claro el nombre final del test. Habría que inventarlo.
2. "Si kimun no acepta sh/not o sh/node anidado, usar la forma equivalente que acepte". No se indica cuál forma usar si falla la primera, ni qué equivalencia vale. Habría que elegir.
3. "Que owl/ esté en el :require del ns de onto.clj (si no está, agregarlo)". Se desconoce el estado actual del `ns`, porque el archivo no está en el input.
4. "Se roba y se generaliza" (Rationale) frente a "Fuera: retirar la regla de sldb". No se sabe si generalizar implica editar `src/specir/data/rules.yaml`, que no figura en Scope ni en Files.
5. "Done When: test_spec_verdict_over_an_sldb_store sigue pasando". El input no dice en qué archivo vive ni cuál es su estado; solo aparece como filtro `-k "verdict"`. Habría que suponer que está en `test_plugin.py`.
6. "kimun-plugin-specir:packages/..." y el directorio de trabajo `SLDB_1/specir` no coinciden. La ruta del plugin no se resuelve dentro del input.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** `ns` y clases `Piece`/`Environment` de `onto.clj`; estructura de `test_plugin.py` y el test de verdict; `pkg.edn`; `rules.yaml` solo como referencia.
- **Cambios previstos:** `rdfs/comment` en `Piece`; tres `NodeShape` más `PieceNotDeprecated` en `onto.clj`; posible `owl/` en `:require`; casos de cumple/viola en `test_plugin.py`.
- **Dependencias:** binario `kimun` vía `KIMUN_BIN`, `pytest`, `scripts/refresh_manifests.py`.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "architecture or domain_and_inheritance or verdict"`; `kimun pkg check --lean --format json` con `"ok": true`; cada forma con caso que cumple y otro que viola; test de verdict sin cambios.

## FUTURO

- Un humano decide si la regla de sldb se generaliza en `rules.yaml` o queda fuera hasta M7.
- Un humano decide el nombre final del test.
- El ejecutor comprueba si kimun acepta `sh/not` y `sh/node` anidado. Es un resultado de validación, no una ambigüedad.
- Retirar la regla de sldb corresponde a M7, otro encargo.
- Commit y cierre del task corresponden al ritual de closeout.
