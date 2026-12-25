## REFORMULACION

- **Propósito:** definir en la ontología de kimun-plugin-specir qué es un estilo (tokens, skins y valores) y qué es una biblioteca de componentes bien formada, mediante cuatro formas SHACL nuevas.
- **Resultado:** clases `DesignToken`, `Skin`, `TokenValue`; relaciones `value-of`, `in-skin`, `uses-token`; cuatro NodeShapes añadidas a `:provides :shapes`; un test con caso que cumple y otro que viola cada forma; `pkg check --lean` en ok.
- **Repo:** kimun-plugin-specir (`packages/specir/onto/`, `tests/test_plugin.py`).
- **Límites:** no se lee CSS de graph_ui ni se modelan los demás aspectos.

## AMBIGUEDADES

1. "severidad Warning en la propiedad (no en el NodeShape…)": no se indica la sintaxis con que se expresa la severidad en la propiedad ni cómo la lee kimun. Obligaría a inventar la forma del `sh/severity`.
2. "value literal: usar rdf/value": no se dice si `rdf/value` está disponible en el namespace de `onto.clj` ni cómo se declara un literal frente a `relation ... {:kind :object}`.
3. "pkg.edn (a mano … luego scripts/refresh_manifests.py)": no se aclara si el script sobrescribe la edición manual ni en qué orden se hace.
4. "pkg check --lean --format json con 'ok': true" aparece en Implementation y Done When, pero no en Validation, que solo lista pytest. Obligaría a decidir si es requisito de cierre.
5. "armado como test_policies_and_business_aspect": ese test de referencia no está en el input, así que no se puede saber su estructura ni su filtro.
6. "se agrega la instancia … y se reporta": no se indica a quién reportar ni dónde, y la condición de activación depende de un test que no se cita.
7. "tv-roto", "comp-raro" usan `Handler` y otras clases sin definir en el input: no se sabe si existen en el plugin.

## DRY-RUN

- **Lecturas hipotéticas:** `onto.clj` (bloque de InterfaceComponent), `pkg.edn`, `tests/test_plugin.py` (patrón de test_policies_and_business_aspect y test_each_knowledge_group_has_its_class), y el commit de M4f como referencia.
- **Cambios previstos:** añadir las tres clases y tres relaciones junto a InterfaceComponent; añadir las cuatro NodeShapes; añadir las cuatro formas a `:provides :shapes`; añadir `test_style_and_components_aspect` con casos de cumplimiento y violación; posiblemente agregar una instancia a datos de otro test.
- **Dependencias:** M4f ya cerrada (referencia de patrón); `refresh_manifests.py` disponible en la raíz del plugin; kimun en `KIMUN_BIN`.
- **Validaciones futuras:** el pytest indicado en Validation; `kimun pkg check --lean --format json` (según punto 4); confirmar que `test_spec_verdict_over_an_sldb_store` pasa sin cambios.

## FUTURO

- Decidir si la instancia añadida a un test existente es aceptable o si hay que cambiar ese test.
- Decidir si `ComponentIsUsed` debe quedar en Warning o pasar a Violation.
- Resolver la extracción de tokens desde CSS de graph_ui (otra micro).
- Resolver si el esquema `specir.onto/Tokens` necesita más tokens que los del caso de prueba.
