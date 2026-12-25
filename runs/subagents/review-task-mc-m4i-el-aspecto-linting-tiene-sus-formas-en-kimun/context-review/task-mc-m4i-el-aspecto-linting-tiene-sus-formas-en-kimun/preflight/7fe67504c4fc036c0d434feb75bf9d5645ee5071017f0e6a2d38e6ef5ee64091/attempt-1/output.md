## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir modele una regla de linter (`LintRule`) y cómo respalda una `Constraint`, con formas SHACL comprobadas por tests.
- **Resultado:** en `onto.clj`, la clase `LintRule`, la relación `run-by` y tres NodeShapes (`LintRuleIsRunByALinter`, `LintRuleHasACode`, `LintRuleBacksAConstraint`). Estas formas se registran en `pkg.edn` (`:provides :shapes`). `test_linting_aspect` cubre un caso que cumple y otro que viola cada forma. `pkg check --lean` da ok y `test_spec_verdict_over_an_sldb_store` pasa sin cambios.
- **Repo:** kimun-plugin-specir (`packages/specir/onto/`, `tests/test_plugin.py`).
- **Límites:** no lee configuración de ruff ni lizard, y no toca otros aspectos.

## AMBIGUEDADES

1. "cita su norma con dcterms/conformsTo, igual que Constraint" (Rationale) frente a Implementation 1, que no define ninguna forma para `conformsTo`. Habría que inventar si es obligatorio y con qué cardinalidad.
2. "Es el patrón de PolicyGovernsSomething" (Implementation 1). Esa forma no está en el input, así que habría que inventar la estructura exacta de `LintRuleBacksAConstraint`.
3. "por la regla del W3C (decisiones.md, 2026-12-18)" (Rationale). El documento no está en el input, y la elección de `dcterms/identifier` no se puede verificar.
4. "Piece" (`sh/class Piece`) y "dcterms ya está en :requires". Ni la clase `Piece` ni el `:requires` actual aparecen, así que habría que asumirlos.
5. "scripts/refresh_manifests.py desde la raíz del plugin" (Scope). Ni el script ni su existencia constan.
6. "armado como test_policies_and_business_aspect". Ese test de referencia no está en el input, así que el formato del filtro es una suposición.
7. "se ajustan sus datos sin tocar sus aserciones" (Implementation 4). No dice qué hacer si un test existente falla y no solo avisa.
8. Ubicación: el directorio de trabajo es `/home/jp/proyectos/SLDB_1/specir`, pero la validación usa `/home/jp/proyectos/kimun-plugins/kimun-plugin-specir`. No consta cuál es el repo correcto.

## DRY-RUN

- **Lecturas previstas:** `onto.clj` (junto a `Constraint`), `pkg.edn`, `tests/test_plugin.py` y `scripts/refresh_manifests.py`.
- **Cambios previstos:** añadir `LintRule`, `run-by` y las tres NodeShapes en `onto.clj`. Añadir las formas a `:provides :shapes` en `pkg.edn`. Regenerar manifiestos con el script. Añadir `test_linting_aspect` con tres casos que cumplen y tres que violan.
- **Dependencias:** binario kimun en `/home/jp/proyectos/kimun/bin/kimun`, Python con pytest, y las clases `Piece`, `Constraint` y el prefijo `dcterms` ya existentes.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "linting or knowledge or verdict"` con `KIMUN_NO_RESIDENT=1`. `kimun pkg check --lean --format json` con `"ok": true`. Las aserciones de `test_spec_verdict_over_an_sldb_store` sin cambios.

## FUTURO

- Decidir si `LintRule` exige `conformsTo` (decisión de modelado para un humano o un nodo de modelado).
- Confirmar el repo correcto y la ubicación del script de manifiestos.
- Decidir qué hacer si un test existente falla en lugar de avisar.
- Decidir qué cuenta como "bloqueo" según la pill de guardrail referenciada.
