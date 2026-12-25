## REFORMULACION

- **Propósito:** cerrar M3 para los nodos y relaciones del spec. `migrate.sh --spec` debe declarar en `kimun/specir/spec.clj` las proposiciones que el reader saca del store de sldb, sobre una copia del proyecto kimun.
- **Resultado:** informe con proposiciones leídas, declaradas y pendientes (cada pendiente con su error), y una comparación de los hallazgos de `kimun doctor` (shapes) antes y después de declarar, en una copia sin readers.
- **Repo:** specIR (`scripts/migrate.sh`, `docs/modelo/migrate.md`, `tests/test_migrate.py`). Ref. `repo-kimun-plugin-specir:4508643`, que solo se lee.
- **Límites:** empieza tras cerrar M3e. Fuera de alcance: borrar store o readers (M7), tocar el plugin, mudar repos reales.
- Es un nodo `task.code`, no un agregado.

## AMBIGUEDADES

1. "las declara como formas en kimun/specir/spec.clj" no dice cómo se traduce `b`, que según el input es "{"term": ...} o un literal" a la sintaxis de `declare add`. Habría que inventar el mapeo.
2. "Usa el mismo truco de ns que ya tiene el script para los átomos" no describe el truco. Habría que inventarlo.
3. "las formas de un mismo sujeto juntas en un (do ...)" no define qué campo es el sujeto (`r`, `a` o `b`).
4. "kimun doctor (categoría shapes: code, doc y detalle)" no fija el formato de salida. Sin él no se puede decidir qué es "iguales" ni "la diferencia exacta".
5. "Done When" acepta "o la diferencia queda listada", mientras que el Rationale pide "el mismo veredicto". No está claro cuál de los dos criterios cierra la tarea.
6. "kimun rechaza al declararla" no define qué código de salida o mensaje cuenta como rechazo frente a éxito.
7. "en una segunda copia ... el lock solo con specir/onto" no dice quién elimina `specir/readers` del lock ni cómo se crea esa copia.
8. "se copia desde ahí" con el fixture `test_spec_verdict_over_an_sldb_store` no indica la ruta destino dentro de specIR.
9. "git worktree o cp -r a /tmp/m3f-ensayo" ofrece dos opciones sin elegir una.
10. La Validation solo lista pytest, pero Done When exige el informe del ensayo (`runs/repro/m3f-informe.md`). No está claro si ese ensayo es parte del cierre.

## DRY-RUN

Ejecución hipotética, sin ejecutar nada:

- **Lecturas:** `scripts/migrate.sh`, `tests/test_migrate.py`, la salida de `kimun declare read --format json` (`data.read-propositions`) y la de `kimun doctor` antes y después.
- **Cambios previstos:** añadir el modo `--spec` a `migrate.sh`; agrupar por sujeto en bloques `(do ...)`; registrar los rechazos como pendientes; crear el caso de test con el fixture copiado; generar `runs/repro/m3f-ensayo.log` y `m3f-informe.md`.
- **Dependencias:** M3e cerrada (ambas tocan `migrate.sh`); binario `kimun` en `KIMUN_BIN`; store sldb del blog y el store real de specIR.
- **Validaciones futuras:** `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=... python -m pytest -q tests/test_migrate.py`; comprobar que declaradas = leídas − pendientes; comparar las listas de shapes de las dos copias.

## FUTURO

- Decidir la política de equivalencia de veredictos (¿igualdad estricta o diferencias documentadas?), que se resuelve al fijar el formato de `doctor`.
- Decidir si el ensayo sobre specIR es requisito de cierre de M3f o solo evidencia.
- Un ejecutor futuro implementa el script y produce el log y el informe del ensayo.
