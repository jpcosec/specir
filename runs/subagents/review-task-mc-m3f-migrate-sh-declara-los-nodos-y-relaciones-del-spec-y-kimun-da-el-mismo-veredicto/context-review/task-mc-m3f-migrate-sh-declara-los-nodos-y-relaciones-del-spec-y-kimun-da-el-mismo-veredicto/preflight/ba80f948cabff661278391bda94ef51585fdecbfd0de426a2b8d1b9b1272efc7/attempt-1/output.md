## REFORMULACION

- **Propósito:** cerrar M3 demostrando que las proposiciones de nodos y relaciones del spec, que hoy solo leen los readers del store de sldb, pasan a formas declaradas en `kimun/specir/spec.clj`, sin pérdidas silenciosas.
- **Resultado:** `migrate.sh --spec --project <copia>` declara las `data.read-propositions` de `kimun declare read --format json` con `kimun declare add`. Las rechazadas van a "no mudados" con su error. Los hallazgos de `kimun doctor` (categoría shapes) se comparan entre la copia con store y la copia con formas declaradas y sin readers.
- **Repo:** specIR (`scripts/migrate.sh`, `docs/modelo/migrate.md`, `tests/test_migrate.py`). El plugin kimun-plugin-specir solo se lee como fuente del fixture.
- **Límites:** no borra el store ni los readers (eso es M7), no toca el plugin ni muda repos reales. Empieza solo tras cerrar M3e.

## AMBIGUEDADES

1. **"en un proyecto kimun que es una copia"**: no dice cómo se crea la primera copia ni con qué comando. Obligaría a inventar el procedimiento de copia previo a `--project`.
2. **"Usa el mismo truco de ns que ya tiene el script para los átomos"** y **"la misma función edn() que ya usa el script"**: el contenido de `migrate.sh` y de `docs/modelo/migrate.md` (sección "Cómo escribe") no está en el input. Obligaría a inventar cómo se escribe el ns y cómo se escapan los literales.
3. **"el require agrega los prefijos que aparezcan en las proposiciones"**: no dice cómo se extrae el prefijo de `specir.onto/handled-by`. Obligaría a inventar la regla de parseo.
4. **"El sujeto es a"**: no dice qué hacer si `a` es un literal, ya que solo se describe `b` con sus dos variantes.
5. **"ensayo sobre una copia del repo specIR (git worktree o cp -r a /tmp/m3f-ensayo)"**: la disyunción no elige opción. Obligaría a decidir el método.
6. **"Iguales cierra la tarea"** y **"los hallazgos de shapes son los mismos"**: no dice si campos como `detalle` pueden contener rutas o ids que cambian entre copias. Obligaría a decidir si la comparación es literal o normalizada.
7. **"Empieza cuando cierre M3e"**: el input no dice el estado actual de M3e. Obligaría a asumir si el gate está cumplido.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** la tarea; `scripts/migrate.sh` (existente, no provisto); `docs/modelo/migrate.md`; `tests/test_migrate.py`; el fixture de `test_spec_verdict_over_an_sldb_store` en el plugin.
- **Cambios previstos:** añadir la opción `--spec` a `migrate.sh` con el flujo de declarar, reintentar por forma y reportar pendientes; documentar `--spec` en `migrate.md`; añadir el caso de fixture en `test_migrate.py`.
- **Dependencias:** M3e cerrado; binario `/home/jp/proyectos/kimun/bin/kimun`; store `.sldb` del fixture y del ensayo; el repo de referencia fijado en `4508643`.
- **Validaciones futuras:** `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=... python -m pytest -q tests/test_migrate.py`; comparación de conjuntos `(code, doc, detalle)` de shapes entre las dos copias; conteo `declaradas = leídas − pendientes`; existencia de `runs/repro/m3f-ensayo.log` y `runs/repro/m3f-informe.md`.

## FUTURO

- Decidir si la diferencia de shapes bloquea el cierre o se acepta como excepción documentada (lo decide el coordinador).
- Confirmar que M3e está cerrado antes de arrancar.
- Elegir entre git worktree y `cp -r` para el ensayo.
- Borrar el store y los readers en M7 (otro nodo).
- Revisar el informe del ensayo y aprobar el cierre de M3 (humano).
