**REFORMULACION**
- **Propósito:** que la ontología de specIR en kimun-plugin-specir describa una regla de linter bien formada (LintRule) y cómo respalda una Constraint, mediante formas SHACL.
- **Resultado:** clase LintRule, relación run-by, tres formas nuevas (LintRuleIsRunByALinter, LintRuleHasACode, LintRuleBacksAConstraint) en pkg.edn, y test_linting_aspect con un caso que cumple y otro que viola cada forma.
- **Repo:** kimun-plugin-specir, con packages/specir/onto/src/specir/onto.clj, packages/specir/onto/pkg.edn y tests/test_plugin.py.
- **Límites:** no leer configuración de ruff o lizard, no tocar otros aspectos, no cambiar aserciones de tests existentes.

**AMBIGUEDADES**
1. "hoy checked-by-rule solo puede apuntar a formas SHACL" (Rationale). El Implementation Path no cambia su rango. Para que constraint-complejidad apunte a lint-c901 habría que inventar si y cómo se amplía.
2. "cita su norma con dcterms/conformsTo, igual que Constraint" (Rationale). Ninguna forma lo exige. Decidir si es obligatorio sería inventar una restricción.
3. "sh/class Piece" (LintRuleIsRunByALinter). El input no dice si Piece existe en onto.clj ni cómo se declara.
4. "lint-c901 LintRule con run-by piece-ruff" frente a la pill: "no escribir pruebas que solo comparan con un literal inline". No se dice si los casos salen de fixture o son datos inline.
5. "las formas viejas sobre Constraint (por ejemplo las de RuleVerified)". No se ubican ni se nombran, así que no se sabe qué filtrar.
6. "Si algún test existente empieza a avisar ... se ajustan sus datos". No se dice qué datos ni qué tests.
7. "armado como test_policies_and_business_aspect". Ese test no está en el input, y el modo de filtrar por nombre de forma es inferido.
8. "lint-sin-codigo sin identifier". No se dice si tiene run-by. Si no lo tiene, también dispara LintRuleIsRunByALinter y el caso no aísla su forma.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** onto.clj (Constraint, checked-by-rule, PolicyGovernsSomething como patrón), pkg.edn, tests/test_plugin.py, scripts/refresh_manifests.py.
- **Cambios previstos:** LintRule y run-by en onto.clj; tres NodeShape; tres entradas en :provides :shapes; test_linting_aspect con tres casos que cumplen y tres que violan.
- **Dependencias:** Constraint y checked-by-rule existentes; Piece (por confirmar); dcterms ya en :requires; kimun en /home/jp/proyectos/kimun/bin/kimun.
- **Validaciones futuras:** pytest con KIMUN_BIN y -k "linting or knowledge or verdict"; refresh_manifests.py; KIMUN_NO_RESIDENT=1 kimun pkg check --lean --format json con "ok": true (exigido en Done When pero ausente de Validation); test_spec_verdict_over_an_sldb_store sin cambios.

**FUTURO**
- Ejecutar el cambio, hacer commit y cerrar con ritual-closeout, actualizando el board. Lo hace el ejecutor.
- Si hay que ampliar el rango de checked-by-rule o exigir conformsTo, lo decide JP.
