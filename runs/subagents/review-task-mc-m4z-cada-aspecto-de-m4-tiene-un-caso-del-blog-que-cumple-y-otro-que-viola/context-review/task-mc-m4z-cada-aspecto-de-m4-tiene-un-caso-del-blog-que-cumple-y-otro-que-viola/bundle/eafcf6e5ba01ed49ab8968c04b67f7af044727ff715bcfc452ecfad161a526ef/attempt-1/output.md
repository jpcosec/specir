## REFORMULACION
- **Propósito:** comprobar que cada aspecto de M4 (dominio y herencia, arquitectura, datos y ETL, políticas, estilo, linting) produce el veredicto esperado sobre casos del blog: uno que cumple y otro que viola.
- **Resultado:** un test nuevo, `test_each_aspect_over_the_blog`, en `tests/test_plugin.py`. Carga el store del blog, declara hechos con `kimun declare add` y afirma el conjunto exacto de hallazgos de formas de M4: una violación por aspecto (seis) y ninguna en los casos que cumplen.
- **Repo:** `kimun-plugin-specir`, con el store `tests/fixtures/blog-store`.
- **Límites:** no cambiar formas ni `onto.clj`; API y testeo quedan fuera; `test_spec_verdict_over_an_sldb_store` sigue sin cambios.

## AMBIGUEDADES
1. "Si hace falta, un archivo de declaraciones de prueba bajo tests/fixtures/ (por ejemplo tests/fixtures/blog-aspects.clj)". Obliga a decidir si se crea ese archivo o se declara inline.
2. "el handler del blog" (caso Dominio). El input no da su identificador, así que habría que inventarlo.
3. "como en los tests de aspecto". Esos tests no están en el input, de modo que se desconoce la sintaxis de `kimun declare add`.
4. "lo que da el Warning ComponentIsUsed" frente a "una violación esperada por aspecto (seis)". No dice si un Warning cuenta como violación.
5. "Los nombres de forma son los de onto.clj". `onto.clj` no está en el input; no puedo verificar que `RuleNamesItsAction-Prohibition` u otras formas existan.
6. "nombrado por una Constraint" (caso Linting). No indica cuál.
7. "Afirma el conjunto exacto de pares ... de las formas de M4" frente a "formas viejas ... sin afirmarlos". No hay lista de qué formas son M4, así que la frontera entre afirmar y solo listar habría que inventarla.
8. "sobre sus elementos reales" frente a "entity-post", "job-export" o "guideline-publicar" declarados. No dice si son hechos nuevos o ya extraídos del store.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** el TaskDoc; las pills de guardrail sin mocks y de trabajo en el plugin; `tests/test_plugin.py` (`_store_workspace`, `_shape_findings`); `tests/fixtures/blog-store/specir/extracted`.
- **Cambios previstos:** añadir `test_each_aspect_over_the_blog` en `tests/test_plugin.py` y, si hace falta, `tests/fixtures/blog-aspects.clj`. No tocar formas ni `onto.clj`.
- **Dependencias:** `kimun` en `/home/jp/proyectos/kimun/bin/kimun` (no el de `~/.local/bin`) y `KIMUN_NO_RESIDENT=1`.
- **Validación futura:** el `pytest -k "each_aspect_over_the_blog or verdict"` del TaskDoc. Si una forma no se comporta como dicen sus micros, se reporta y no se simula.

## FUTURO
- Un ejecutor produce el test y el reporte de avisos de formas viejas sobre elementos nuevos, sin afirmarlos.
- Un humano decide si un Warning cuenta como violación, qué formas son de M4 y si los elementos nuevos se declaran o se añaden al store del blog.
- El ritual de cierre produce el commit tras la validación.
