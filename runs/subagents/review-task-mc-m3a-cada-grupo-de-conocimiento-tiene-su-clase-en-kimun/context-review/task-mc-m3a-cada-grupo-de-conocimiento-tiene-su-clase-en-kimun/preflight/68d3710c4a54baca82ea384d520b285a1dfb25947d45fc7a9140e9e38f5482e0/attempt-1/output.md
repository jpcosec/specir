**REFORMULACION**
- **Propósito:** que kimun-plugin-specir declare una clase por grupo de conocimiento de deskops, con su forma de verificación, comprobada por un test.
- **Resultado:** en `onto.clj`, un bloque `;; Knowledge (M3)` con Decision, Guideline, Term y Constraint, más las relaciones `decision-context` y `decision-consequences`. En `test_plugin.py`, `test_each_knowledge_group_has_its_class` con tres comprobaciones. Manifiestos regenerados, pytest y `kimun pkg check --lean` en verde.
- **Repo:** kimun-plugin-specir (`packages/specir/onto`, `tests/`).
- **Límites:** no tocar `migrate.sh`, no mudar átomos, no cambiar `specir.onto/Policy`, no tocar specIR.

**AMBIGUEDADES**
1. «Tabla supuesta, a la espera del OK de JP: desk/drawer/plans/modelo-coherente/m3-clases-propuestas.md». La tabla no está en el input, y el mapeo grupo→clase depende de ella sin aprobar. Obligaría a inventar el mapeo.
2. «lista en desk/drawer/plans/modelo-coherente/m3-grupos.yaml». Ni la lista ni los 162 átomos aparecen. No se sabe si hay más grupos que los cinco nombrados.
3. «Relaciones nuevas decision-context y decision-consequences ({:kind :property})». No se dan dominio, rango ni formato de las relaciones existentes.
4. «la de ReplacementIsImplemented». Su nombre no se muestra, así que no puedo confirmar que exista.
5. «PersonVerified», «AnchorVerified», «RuleVerified», «_shape_findings», «_store_workspace». Ninguna definición aparece: no se sabe qué exige cada forma de verificación ni qué firma tienen los helpers.
6. «declara un elemento de cada clase en estado implementado» y «con lo que piden, ninguna de las cuatro da Violation». No se define qué campos exigen Guideline y Term, ni qué es el estado «implementado». El criterio (c) queda sin contenido verificable para esas dos clases.
7. «escrita igual que las clases que ya hay». Las clases existentes no se dan.
8. Ubicación: el directorio de trabajo es `SLDB_1/specir`, pero la validación corre en `/home/jp/proyectos/kimun-plugins/kimun-plugin-specir`. Además, «los manifiestos regenerados» no especifica cuáles.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** `onto.clj` (clases, relaciones y nombre de la relación de reemplazo), `tests/test_plugin.py` (helpers y tests de M1), `scripts/refresh_manifests.py`.
- **Cambios previstos:** bloque `;; Knowledge (M3)` con cuatro clases y dos propiedades; test nuevo; regeneración de manifiestos.
- **Dependencias:** OK sobre la tabla; existencia de las clases *Verified y de la relación de reemplazo; binario `kimun` en `KIMUN_BIN`.
- **Validaciones futuras:** `KIMUN_NO_RESIDENT=1 KIMUN_BIN=... python -m pytest -q tests/test_plugin.py`, las tres comprobaciones del test y `kimun pkg check --lean`.

**FUTURO**
- JP aprueba o corrige `m3-clases-propuestas.md`.
- Otro nodo asigna los 162 átomos a grupos y ejecuta la mudanza y `migrate.sh`.
- JP confirma si la lista de grupos de `m3-grupos.yaml` es exhaustiva.
