REFORMULACION
- Propósito: que migrate.sh --spec declare en kimun/specir/spec.clj las proposiciones (r a b) que los readers de kimun-plugin-specir extraen del store de sldb, en una copia del proyecto, y que kimun doctor dé los mismos hallazgos de shapes antes y después de la mudanza (cierre de M3).
- Resultado: script ampliado, tests/test_migrate.py en verde, y un informe de ensayo sobre una copia de specIR (runs/repro/m3f-informe.md) con proposiciones leídas, declaradas y pendientes (con error), más la comparación de hallazgos de shapes.
- Repo: specIR (/home/jp/proyectos/SLDB_1/specir). Archivos: scripts/migrate.sh, docs/modelo/migrate.md, tests/test_migrate.py. Dependencias: cierre de task-mc-m3e.
- Límites: no borra el store ni los readers (M7), no toca el plugin kimun-plugin-specir ni muda repos reales. Solo copias.

AMBIGUEDADES
1. "Las proposiciones del spec ya las produce el reader" / "kimun declare read --format json da data.read-propositions": no consta que ese campo exista en la salida actual de kimun; el input solo muestra `data.files` en el código existente. Obligaría a inventar la forma exacta del JSON.
2. "Se copia desde ahí [kimun-plugin-specir/tests/test_plugin.py]": el fixture del blog se nombra, pero no se da su contenido. Obligaría a inventar el store de prueba.
3. "Una proposición que kimun rechaza al declararla no detiene el script": no se define si el reintento forma por forma usa el mismo `add` con una sola forma (que el script documenta como no válido para más de una forma) ni cómo se distingue un (do ...) rechazado de uno aceptado.
4. "los hallazgos de shapes ... comparados como conjunto de (code, doc, detalle)": no se especifica la forma del JSON de `kimun doctor --format json` ni el nombre de la categoría. Obligaría a inventarla.
5. "La segunda copia... en ella se reescribe kimun.lock.edn solo con specir/onto. El script lo hace solo.": no está dicho si el script hace esa reescritura dentro de migrate.sh o si la hace el ensayo; el texto de la tarea lo atribuye a ambos.
6. "Empieza cuando cierre M3e": el estado de M3e no consta en el input; solo que está en `depends_on`.
7. Eje de ruta: "git worktree o cp -r a /tmp/m3f-ensayo": dos opciones sin criterio para elegir.

DRY-RUN
- Lecturas: task-mc-m3e, scripts/migrate.sh (funciones `preparar`, `ids_existentes`, `add`), docs/modelo/migrate.md, tests/test_migrate.py, salida de `kimun declare read` y `kimun doctor` sobre la copia.
- Cambios previstos: añadir a migrate.sh un modo `--spec` que lea data.read-propositions, arme `(r a b)` con `edn()` y `term_id`-like para símbolos, agrupe por sujeto en `(do ...)` y reintente forma por forma; añadir a test_migrate.py el caso del blog; documentar en migrate.md; generar runs/repro/m3f-ensayo.log e informe.
- Dependencias: kimun en KIMUN_BIN, paquete specir/onto, store de sldb del blog y del specIR, git.
- Validaciones futuras: `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=... python -m pytest -q tests/test_migrate.py`; comparación de hallazgos de shapes antes/después; si difieren, la tarea no cierra y se reporta fila por fila.

FUTURO
- Un ejecutor futuro implementa el modo --spec y los tests.
- El coordinador decide si una diferencia de hallazgos de shapes bloquea el cierre de M3.
- JP confirma la tabla de grupos y la forma real del JSON de kimun si difiere de lo supuesto.
