## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir defina en términos ODRL qué es una Guideline bien formada: tiene reglas, y cada regla nombra su acción y su objeto.
- **Resultado:** tres NodeShapes nuevos en `onto.clj` (GuidelineHasARule, RuleNamesItsAction, RuleNamesItsTarget), registrados en `pkg.edn` bajo `:provides :shapes`, y un test con casos que cumplen y que violan cada forma. `kimun pkg check --lean` debe dar ok.
- **Repo:** kimun-plugin-specir.
- **Límites:** no tocar PolicyReachesTheInterface, los extractores ni los demás aspectos.

## AMBIGUEDADES

1. Cita: "Si kimun no acepta sh/targetObjectsOf, usar sh/property sobre Guideline… y sh/node hacia una forma…". No se sabe si kimun lo soporta. La rama alternativa no fija la forma exacta de `sh/node`, así que habría que inventarla.
2. Cita: "una forma por relación si kimun no acepta varias en un target". No queda claro si RuleNamesItsAction son tres shapes con nombres distintos o uno solo. Obliga a elegir nombres no listados.
3. Cita: "sh/or de tres formas con nombre (GuidelineHasAPermission, GuidelineHasAProhibition, GuidelineHasAnObligation)". No se indica si esas formas internas también van en `:provides :shapes`.
4. Cita: "odrl/target una DomainOperation". No se nombra ninguna instancia existente, así que hay que inventar la referencia.
5. Cita: "rule-pron, que tiene action y target". No se dan los valores de action ni de target para el caso que cumple.
6. Cita: "test_policies_and_business_aspect, armado como test_architecture_aspect". No se dice si ese test ya existe o hay que crearlo.
7. Cita: "scripts/refresh_manifests.py desde la raíz del plugin". Esa ruta no aparece en `files`, y no se sabe si el script existe.
8. La severidad de GuidelineHasARule no se indica. Solo están dadas las de RuleNamesItsAction (Violation) y RuleNamesItsTarget (Warning).

## DRY-RUN

- **Lecturas:** el bloque PolicyReachesTheInterface de `onto.clj` como patrón; `:provides :shapes` en `pkg.edn`; `test_policies_and_business_aspect` en `tests/test_plugin.py` para el filtro y el formato de hallazgo.
- **Cambios previstos:** tres NodeShapes nuevos en `onto.clj`; entradas nuevas en `pkg.edn`; un test con 2 casos que cumplen (guideline-tests, guideline-sin-pron) y 3 que violan (guideline-vacia, guideline-sin-accion, guideline-vaga); regenerar manifiestos con el script.
- **Dependencias:** `odrl` ya está en `:requires`. M4e precede en serie y no figura en `depends_on`.
- **Validaciones futuras:** `KIMUN_NO_RESIDENT=1 KIMUN_BIN=… python -m pytest -q tests/test_plugin.py -k "policies_and_business or knowledge or verdict"`; `kimun pkg check --lean --format json` con `"ok": true`; `test_spec_verdict_over_an_sldb_store` sin cambios.

## FUTURO

- Un humano o un nodo posterior decide qué rama usar (`sh/targetObjectsOf` o el fallback) según la salida real de kimun.
- Un humano decide la severidad de GuidelineHasARule.
- Confirmar que M4e ya cerró antes de empezar, por el orden serial.
