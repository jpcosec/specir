## REFORMULACION

- **Propósito:** que la ontología de `kimun-plugin-specir` defina qué es una arquitectura bien formada, usando formas SHACL para piezas deprecadas, dependencias entre piezas y activación de entornos.
- **Resultado:** en `onto.clj`, un comentario en `Piece` sobre `owl:deprecated` e `isReplacedBy`, y cuatro NodeShapes: `NoDependencyOnADeprecatedPiece` (con `PieceNotDeprecated`), `PieceDependsOnPieces` y `EnvironmentActivatesPieces`. En `tests/test_plugin.py`, un caso que cumple y otro que viola cada forma nueva. Los manifiestos se regeneran y `kimun pkg check --lean` debe dar ok.
- **Repo:** `kimun-plugin-specir`, con `onto.clj`, `test_plugin.py` y manifiestos.
- **Límites:** no se retira la regla de sldb (M7), no se toca el extractor de dependencias ni otros aspectos.

## AMBIGUEDADES

1. "Si kimun no acepta sh/not o sh/node anidado, usar la forma equivalente que acepte". No se indica si kimun soporta esas construcciones; obligaría a suponerlo.
2. "sh/property con path owl/deprecated y sh/in [false]". No se dice si una pieza sin `owl:deprecated` cuenta como no deprecada; obligaría a elegir la semántica.
3. "Que owl/ esté en el :require del ns". Solo se menciona `owl/`; no se indica si `dcterms/`, `sh/` y `rdfs/` ya están declarados.
4. "piece-raro depends-on un Handler". La clase `Handler` no aparece en el input; no se sabe si existe en la ontología.
5. "Piece closeMatch schema:SoftwareSourceCode" aparece en Rationale, pero no en Implementation Path; no queda claro si debe añadirse.
6. "y los manifiestos (pkg.edn)" en Scope, frente a "refresh_manifests.py" en Implementation Path; no se sabe qué archivos se editan a mano y cuáles se generan.
7. Rationale remite a "notas en su inbox del 2026-12-18", fuente que no está en el input.

## DRY-RUN

Ejecutor hipotético, sin ejecutar nada:

- **Lecturas:** ns y clases `Piece`/`Environment` en `onto.clj`; `test_domain_and_inheritance_aspect` en `test_plugin.py`; `rules.yaml` como referencia; `refresh_manifests.py` y `pkg.edn`.
- **Cambios previstos:** comentario en `Piece`; cuatro NodeShapes; posible `:require` de `owl/`; test `test_architecture_aspect` con casos de cumplimiento y de violación, filtrados por nombre de forma; regeneración de manifiestos.
- **Dependencias:** binario `KIMUN_BIN`, pytest, `refresh_manifests.py`, ontología con `Piece`, `Environment` y `Handler`.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "architecture or domain_and_inheritance or verdict"`; `kimun pkg check --lean --format json` con `"ok": true`; `test_spec_verdict_over_an_sldb_store` sin cambios.

## FUTURO

- Definir la semántica de piezas sin `owl:deprecated` (decisión humana, ver ambigüedad 2).
- Confirmar el soporte de `sh/not` en kimun o aprobar la alternativa (decisión humana).
- Crear o localizar la clase `Handler`, si no existe (otro nodo).
- Revisar las notas de Hydra y EARL del inbox, que sustentan el Rationale (fuente externa).
