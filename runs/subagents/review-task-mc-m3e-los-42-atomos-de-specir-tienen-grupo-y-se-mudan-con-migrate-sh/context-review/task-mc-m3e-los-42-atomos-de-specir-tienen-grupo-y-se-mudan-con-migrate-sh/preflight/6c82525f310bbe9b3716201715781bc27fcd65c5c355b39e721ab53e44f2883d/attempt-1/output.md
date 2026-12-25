## REFORMULACION

- **Propósito:** asignar grupo, o marcar `de_proceso`, a los 42 átomos de `desk/atoms` de specIR, para mudarlos a kimun junto con los 162 de deskops (M3).
- **Resultado:** `m3-grupos-specir.yaml` con una fila o id por átomo; `migrate.sh` con `--origen` y `--checkout` (`--deskops` como alias); caso de test para prefijo y choque de ids; ensayo en `/tmp/m3e-ensayo` con log e informe en `runs/repro/`.
- **Repo:** specir.
- **Límites:** no mudar repos reales, no tocar nodos del spec ni la ontología, los checkouts de origen son solo lectura.

## AMBIGUEDADES

1. "Hay un ensayo sobre una copia que muda los de specIR junto con los de deskops" (Goal) contradice el paso 6, "Ensayo: … correr primero deskops". No se sabe si el ensayo ya existe o hay que crearlo, ni cómo se crea el proyecto kimun nuevo.
2. "--origen <nombre> (por defecto deskops)" (paso 3) y "se agrega la opción nueva --checkout <ruta>" (aclaración 5) no dicen si son dos opciones independientes o si `--origen` solo nombra el prefijo.
3. "otro, no se muda" (paso 1, aclaración 4) no dice si `otro` también se excluye o solo `no sé`.
4. "se elige el que mejor lo describe" (aclaración 3) no define "mejor". Las definiciones están en `inventario.md` y `decisiones.md`, que no se incluyeron.
5. "retirados_desde_el_inventario" (paso 2) no se explica: no se sabe qué átomos van ahí ni cómo se llenan.
6. "no se pisa: va a no mudados" (paso 4) no dice qué versión conserva el destino ni el orden de ejecución, que solo se deduce del paso 6.
7. "kimun declare read sin errores" (Done When) no define sus argumentos. Tampoco hay número esperado de choques, así que el "conteo final cuadra" no se puede comprobar.

## DRY-RUN

- **Lecturas previstas:** los 42 archivos de `desk/atoms`, `m3-grupos.yaml`, `inventario.md` (secciones 2 y 3), `decisiones.md`, `scripts/migrate.sh`, `tests/test_migrate.py`, `docs/modelo/migrate.md`.
- **Cambios previstos:** crear `m3-grupos-specir.yaml`; añadir `--origen` y `--checkout` a `migrate.sh`; actualizar `docs/modelo/migrate.md` y `tests/test_migrate.py`; generar `runs/repro/m3e-ensayo.log` y `m3e-informe.md`.
- **Dependencias:** binario `/home/jp/proyectos/kimun/bin/kimun` (`KIMUN_BIN`), `PYTHONHASHSEED=0`, `KIMUN_NO_RESIDENT=1`, checkouts de deskops y specIR.
- **Validaciones futuras:** `pytest -q tests/test_migrate.py`; 42 filas o ids en `m3-grupos-specir.yaml`; log sin errores; conteos por clase de ambos orígenes; `git status` sin cambios en `desk/atoms` de los checkouts.

## FUTURO

- Un ejecutor clasifica los 42 átomos y escribe el YAML.
- Un humano decide si los átomos de dos grupos se mudan con `segundo_grupo` o no, y si `otro` y `no sé` se excluyen.
- Un humano decide el paso de mudar los repos reales, fuera de este encargo.
