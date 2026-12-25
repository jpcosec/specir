## REFORMULACION

- **Propósito:** que los 42 átomos propios de specIR (`desk/atoms`) tengan grupo y puedan mudarse a kimun con `migrate.sh`, igual que los 162 de deskops (M3).
- **Resultado:** `m3-grupos-specir.yaml` con una fila o un id en `de_proceso` por átomo; `migrate.sh` con `--origen` (y `--checkout` como ruta de origen); un caso en `tests/test_migrate.py`; un ensayo en `/tmp/m3e-ensayo` con log e informe en `runs/repro`.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** no muda repos reales, no toca nodos del spec ni la ontología, no modifica `desk/atoms` de ningún origen.

## AMBIGUEDADES

1. "Las definiciones de cada grupo están en el inventario de deskops… inventario.md, sección 2". La aclaración dice "los archivos citados están en el repo", pero ese inventario está en `/home/jp/proyectos/SLDB_1/deskops/`, fuera de specir. Sin él, habría que inventar las definiciones de los grupos.
2. "Se aplica la regla de JP del 2026-12-18 (decisiones.md)". `decisiones.md` no está en el input. La regla es solo una frase y no separa decisión, política, estándar y restricción. `migrate.sh` mapea estándar y restricción a la misma clase, así que habría que inventar ese criterio.
3. "Se elige el que mejor lo describe como grupo". No hay criterio para elegir entre dos grupos.
4. "Con el mismo formato y los mismos grupos que m3-grupos.yaml". Ese archivo no está en el input, y tampoco se define `retirados_desde_el_inventario`.
5. El paso 3 añade `--origen <nombre>` con `--deskops` como alias de `--checkout`. La aclaración 5 dice "se agrega la opción nueva `--checkout <ruta>`". No queda claro si ambas coexisten ni qué nombre de origen recibe specIR.
6. El paso 6 pide que "el conteo cuadre" con 147 + los de specIR que se mudan − choques. Cuántos de specIR se mudan no se sabe hasta clasificar, así que el criterio de cuadre aún no se puede comprobar.

## DRY-RUN

- **Lecturas:** los 42 archivos de `specir/desk/atoms`; `inventario.md` (secciones 2 y 3, fuera del repo); `m3-grupos.yaml` y `decisiones.md`; `migrate.sh`, `docs/modelo/migrate.md`, `tests/test_migrate.py`.
- **Cambios previstos:** crear `m3-grupos-specir.yaml`; en `migrate.sh`, añadir `--origen`/`--checkout`, el prefijo `<nombre>.atoms/<id>`, el identificador `<nombre>:desk/atoms/<ruta>@<sha>` y la detección de choques por id sin prefijo; actualizar `docs/modelo/migrate.md`; añadir el caso de specIR en `tests/test_migrate.py`.
- **Dependencias:** binario `/home/jp/proyectos/kimun/bin/kimun`, paquete `specir/onto`, checkouts de deskops y specir.
- **Validaciones futuras:** `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=… python -m pytest -q tests/test_migrate.py`; ensayo en `/tmp/m3e-ensayo` (primero deskops, luego specir) con `kimun declare read` sin errores; informe con conteos por clase; `git status` de ambos orígenes sin cambios en `desk/atoms`; cuadre del conteo final.

## FUTURO

- Una persona confirma la tabla de grupos (hoy "supuesta") y los criterios de decisión, política, estándar y restricción.
- Una persona decide qué pasa con un término que existe en ambos orígenes (hoy: no se pisa).
- Una persona decide el nombre de las opciones (`--origen` o `--checkout`).
- Un nodo ejecutor clasifica los 42 átomos y escribe `m3-grupos-specir.yaml`.
- Una persona revisa los dudosos del informe.
- Una persona decide si M3c corre sobre specIR real.
