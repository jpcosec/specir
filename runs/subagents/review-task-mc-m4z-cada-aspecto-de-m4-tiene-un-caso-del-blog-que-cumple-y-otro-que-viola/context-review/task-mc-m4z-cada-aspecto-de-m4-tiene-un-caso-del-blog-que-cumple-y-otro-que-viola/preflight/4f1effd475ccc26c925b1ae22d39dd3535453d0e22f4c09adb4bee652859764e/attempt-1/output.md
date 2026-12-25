## REFORMULACION
- **Propósito:** comprobar, sobre el store real del blog, que cada uno de los seis aspectos de M4 (dominio, arquitectura, datos, políticas, estilo, linting) produce exactamente una violación en su caso que viola y ninguna en su caso que cumple.
- **Resultado:** un test nuevo, `test_each_aspect_over_the_blog`, en `tests/test_plugin.py`. Declara hechos sobre elementos del blog y afirma el conjunto exacto de pares (doc, forma) de los hallazgos de M4.
- **Repo:** `kimun-plugin-specir`.
- **Límites:** no cambiar formas ni `onto.clj`; API y testeo quedan fuera; `test_spec_verdict_over_an_sldb_store` no se modifica.

## AMBIGUEDADES
1. "Los nombres de forma son los de onto.clj": `onto.clj` no está en el input. Nombres como `EntitySpecializesAnEntity` o `NoDependencyOnADeprecatedPiece` no pueden verificarse; obligaría a asumir que existen tal cual.
2. "el handler del blog", "el control", "la acción", "la API de tests/fixtures/blog-store/specir/extracted": no dan identificadores. Obligaría a inventar los ids reales.
3. "op-post-publish ya writes table-posts (extraído)": no se sabe si esa relación está en el store. Si no está, el caso que cumple de datos depende de declararla.
4. "_store_workspace y _shape_findings": se citan como existentes sin firma. No queda claro si las declaraciones mutan la fixture o una copia.
5. "una violación esperada por aspecto" frente a "conjunto exacto de pares": no se define si los avisos de formas viejas sobre elementos nuevos (p. ej. `EntityHasAttributes`) entran en ese conjunto exacto.
6. "el Warning ComponentIsUsed": no se dice si un Warning cuenta como violación para el recuento de seis.
7. "constraint-complejidad" y `piece-backend`: no se indica si ya existen en el store o hay que declararlos, y con qué fuente.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `tests/test_plugin.py` (helpers y test de veredicto existente), `tests/fixtures/blog-store/specir/extracted` (ids reales), `onto.clj` (nombres de forma), README del plan.
- **Cambios previstos:** añadir `test_each_aspect_over_the_blog`. Opcionalmente, `tests/fixtures/blog-aspects.clj` con las declaraciones de seis aspectos × dos casos.
- **Dependencias:** binario `kimun` en `KIMUN_BIN`, store del blog bajo git, formas M4 vigentes.
- **Validaciones futuras:** el comando pytest indicado con `-k`; comprobar seis pares (doc, forma) de violación y ninguna forma M4 sobre los elementos que cumplen; el test de veredicto sin cambios.

## FUTURO
- Decidir si los avisos de formas viejas sobre elementos nuevos entran en el conjunto exacto.
- Decidir si un Warning cuenta como violación.
- Decidir si la relación de `op-post-publish` se extrae o se declara en la fixture.
- Decidir si las declaraciones van inline o en `blog-aspects.clj`.
- Reportar si alguna forma no se comporta como dijeron sus micros (lo produce el ejecutor, no es ambigüedad).
