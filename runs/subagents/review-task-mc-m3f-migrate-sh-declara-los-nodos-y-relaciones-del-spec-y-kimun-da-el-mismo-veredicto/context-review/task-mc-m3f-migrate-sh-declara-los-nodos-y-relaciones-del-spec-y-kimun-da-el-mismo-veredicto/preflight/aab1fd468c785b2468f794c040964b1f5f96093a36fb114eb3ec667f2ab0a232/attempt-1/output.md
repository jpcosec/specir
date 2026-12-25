**REFORMULACION**

- **Propósito:** cerrar M3 en lo que toca a nodos y relaciones del spec. `migrate.sh --spec` toma las proposiciones que sacan los readers de kimun-plugin-specir (`data.read-propositions` de `kimun declare read --format json`) y las declara como formas en `kimun/specir/spec.clj` de una copia del proyecto.
- **Resultado:** en la copia, `kimun doctor` da los mismos hallazgos de shapes (code, doc, detalle) antes de declarar, leyendo el store, y después, con el lock solo con `specir/onto`. Las proposiciones rechazadas quedan en "no mudados" con su error. Un informe cuenta leídas, declaradas y pendientes. Además pasa `tests/test_migrate.py` y hay un ensayo sobre una copia de specIR.
- **Repo:** specIR (`scripts/migrate.sh`, `docs/modelo/migrate.md`, `tests/test_migrate.py`). Se lee el fixture de `kimun-plugin-specir/tests/test_plugin.py` sin tocarlo.
- **Límites:** no borra el store ni los readers (eso es M7), no toca el plugin, no muda repos reales. Empieza solo después de cerrar M3e.

**AMBIGUEDADES**

1. "Usa el mismo truco de ns que ya tiene el script para los átomos" y "El truco de ns es el de migrate.sh y docs/modelo/migrate.md, sección Cómo escribe". El encargo no describe ese truco, así que habría que inventarlo.
2. "el require agrega los prefijos que aparezcan en las proposiciones". No se dice cómo se traduce `specir.onto/handled-by` a un alias de require.
3. "Si un (do ...) se rechaza, se reintenta forma por forma". No queda claro si un rechazo dentro del `do` invalida el sujeto entero antes del reintento.
4. "Iguales cierra la tarea" frente a "Done When: … o la diferencia queda listada una por una". La primera regla no cierra con diferencia y la segunda sí. Habría que decidir cuál manda.
5. La segunda copia cambia el lock. Puede que doctor produzca hallazgos nuevos solo por no tener readers, y el encargo no dice cómo tratarlos al comparar.
6. "git worktree o cp -r a /tmp/m3f-ensayo". La elección queda abierta. Tampoco se indica dónde está el store `.sldb` real.
7. La ruta del repo del plugin y del `KIMUN_BIN` del test no aparecen en el encargo.
8. "runs/repro/m3f-ensayo.log" no dice si la ruta es relativa a specIR o a la copia.

**DRY-RUN** (hipotético, nada ejecutado)

- **Lecturas:** `migrate.sh`, `docs/modelo/migrate.md` (sección Cómo escribe), `tests/test_migrate.py`, el fixture del plugin, el store de la copia y su `kimun.lock.edn`, la salida JSON de `declare read` y de `doctor`.
- **Cambios previstos:** rama `--spec` en `migrate.sh`; `kimun/specir/spec.clj` en la copia; el test; `runs/repro/m3f-ensayo.log` y `runs/repro/m3f-informe.md`. El encargo no lista estos dos últimos entre los archivos del alcance.
- **Dependencias:** M3e cerrada (ambas tocan `migrate.sh`), binario kimun, fixture del plugin.
- **Validaciones:** el comando de pytest indicado; conteo leídas = declaradas + pendientes; comparación de conjuntos de hallazgos de shapes entre copias.

**FUTURO**

- Un humano decide cómo se cierra con diferencia: la regla "no cierra" o la del Done When.
- Un humano decide la ubicación del ensayo (worktree o `/tmp`) y de la ruta del store real.
- El coordinador recibe la lista de diferencias si las hay.
