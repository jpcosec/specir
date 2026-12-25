## REFORMULACION

- **Nodo:** `task-mc-m3f`, tipo `task.code`. Es ejecutable por un ejecutor futuro, no un agregado, así que no hay hijos que recorrer.
- **Propósito:** cerrar M3 para nodos y relaciones del spec. Lo que los readers de kimun-plugin-specir leen del store de sldb debe quedar declarado como formas en `kimun/specir/spec.clj`, en una copia.
- **Resultado:** un modo `migrate.sh --spec --project <copia>` que declara las read-propositions con `kimun declare add` e informa leídas, declaradas y pendientes con su error. Además, un veredicto que compara los hallazgos de `kimun doctor` (shapes) con el store y sin él.
- **Repo:** specir (`scripts/migrate.sh`, `docs/modelo/migrate.md`, `tests/test_migrate.py`). El ensayo corre sobre una copia de specIR.
- **Límites:** no borra store ni readers (eso es M7), no toca el plugin, no muda repos reales. Empieza al cerrar M3e.

## AMBIGUEDADES

1. "kimun declare read --format json da data.read-propositions" frente a `test_migrate.py`, que lee `out["data"]["files"]` y `f["propositions"]`. Obliga a inventar qué forma emite realmente `declare read`.
2. "migrate.sh --spec --project <copia>": el script solo acepta `--deskops`, `--project`, `--lista` y `--onto`. Obliga a decidir la interfaz.
3. "crea `--to kimun/specir/spec.clj --context specir.spec`": el script fija `specir.conocimiento` y `conocimiento.clj`. Obliga a decidir ns y archivo.
4. "b es {"term": ...} o un literal": no dice cómo traducir un literal a EDN ni qué relación usar. Obliga a inventar la traducción.
5. "una proposición que kimun rechaza ... no detiene el script" frente a "las formas de un mismo sujeto juntas en un (do ...)". No está claro si la unidad pendiente es la proposición o el sujeto.
6. "guardar los hallazgos de kimun doctor" y "iguales, o la diferencia exacta": no se define el formato ni la clave de comparación.
7. "una segunda copia que tiene el spec.clj declarado": no dice cómo se crea.
8. "git worktree o cp -r": dos caminos sin elegir, y no explica cómo la copia recibe el lock con readers.
9. "el mismo fixture que usa test_spec_verdict_over_an_sldb_store": el fixture no está en el input. Obliga a asumir su contenido.
10. Done When: "o la diferencia queda listada" hace que cualquier resultado cumpla. El criterio no discrimina.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** el TaskDoc, `migrate.sh`, `docs/modelo/migrate.md`, `tests/test_migrate.py`, la salida de `kimun declare read` sobre una copia y el fixture del plugin (fuera del input).
- **Cambios previstos:** un modo `--spec` en `migrate.sh` (ns, archivo `spec.clj` y granularidad por proposición o por sujeto), una sección en `docs/modelo/migrate.md`, un caso en `tests/test_migrate.py` y `runs/repro/m3f-ensayo.log` y `m3f-informe.md`.
- **Dependencias:** M3e cerrado (ambos tocan `migrate.sh`), binario kimun vía `KIMUN_BIN`, paquete `specir/onto` y el store `.sldb` real para el ensayo.
- **Validaciones futuras:** el pytest del TaskDoc, y el informe del ensayo con leídas, declaradas, pendientes y la comparación de shapes.

## FUTURO

- Otro nodo implementa el modo `--spec` y el caso de test.
- Decisiones humanas: la interfaz final de `--spec`, la unidad de pendiente, el formato de comparación de shapes, si una diferencia cuenta como éxito, de dónde sale el fixture del plugin y el paso a M7.
