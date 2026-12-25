## REFORMULACION
- **Propósito:** que specIR exprese, en términos ODRL, qué es una política o regla de negocio bien formada, mediante formas SHACL nuevas. Es el aspecto políticas y negocio dentro de M4, tras M4e.
- **Resultado:** en `onto.clj`, tres formas nuevas (`GuidelineHasARule`, `RuleNamesItsAction`, `RuleNamesItsTarget`) registradas en `pkg.edn` (`:provides :shapes`). Un test con un caso que cumple y otro que viola por forma, y `kimun pkg check --lean` en ok.
- **Repo:** `kimun-plugin-specir`.
- **Límites:** no tocar `PolicyReachesTheInterface` ni sus ramas, los extractores ni los demás aspectos.

## AMBIGUEDADES
1. "Si kimun no acepta sh/targetObjectsOf, usar sh/property sobre Guideline…": no se sabe si kimun lo soporta. Habría que inventar el respaldo y su contrato.
2. "(una forma por relación si kimun no acepta varias en un target…)": no queda claro si `RuleNamesItsAction` son tres formas o una con `sh/or`.
3. "guideline-sin-pron con odrl/prohibition rule-pron, que tiene action y target": no se dan los valores de action ni de target.
4. "rule-cubrir… odrl/target una DomainOperation": no se nombra qué DomainOperation existe.
5. "armado como test_architecture_aspect (el filtro y el formato de hallazgo se copian de ahí)": ese archivo no está en el input. El filtro y el formato serían inventados.
6. "scripts/refresh_manifests.py": no se describe qué regenera ni si pisa la edición manual de `pkg.edn`.
7. Validación con `-k "policies_and_business or knowledge or verdict"`: "knowledge" no se vincula a ningún test nombrado.
8. `KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun`, mientras la memoria dice usar `bin/kimun` del repo. El binario correcto no está fijado.
9. La severidad de `GuidelineHasARule` no se indica; solo se fijan Violation y Warning para las otras dos.
10. "decisiones.md" (Rationale) no está en el input; solo lo respalda el resumen de memoria.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `onto.clj` (formas de Policy y Guideline), `pkg.edn`, `tests/test_plugin.py` (`test_policies_and_business_aspect` y su filtro).
- **Cambios previstos:** tres `NodeShape` nuevas en `onto.clj`; tres IDs en `:provides :shapes` de `pkg.edn`; regenerar manifiestos; un test con casos que cumplen y violan.
- **Dependencias:** `odrl` ya en `:requires`; kimun con soporte para `targetClass`, `sh/or`, `sh/minCount` y severidad.
- **Validaciones futuras:** el pytest indicado; `kimun pkg check --lean --format json` con `"ok": true`; `test_spec_verdict_over_an_sldb_store` sin cambios.

## FUTURO
- Un ejecutor decide, tras probar, si kimun acepta `sh/targetObjectsOf` o se usa el respaldo con `sh/node`.
- Un humano decide la severidad de `GuidelineHasARule` (ambigüedad 9) y la forma de `RuleNamesItsAction` (ambigüedad 2).
- Un nodo posterior decide si se liga algún átomo o pill: `pills` y `atoms` están vacíos.
