## REFORMULACION

- **Propósito:** escribir `scripts/migrate.sh` de specIR, que lea `m3-grupos.yaml` y los átomos de deskops y declare cada átomo que corresponde en un proyecto kimun con `kimun declare add`. Se ensaya sobre una copia.
- **Resultado:** `scripts/migrate.sh`, `docs/modelo/migrate.md` y `tests/test_migrate.py` con la suite pasando. Además, un ensayo en `/tmp` con log e informe en `runs/repro/`.
- **Repo:** specIR (`/home/jp/proyectos/SLDB_1/specir`). deskops se lee y no cambia.
- **Límites:** no corre la migración real (M3c), no borra átomos de deskops, no toca kimun-plugin-specir. Empieza cuando M3a esté cerrada.

## AMBIGUEDADES

1. "El ensayo debe dar 147 menos los no mudados" frente a "No se mudan otro (12) ni no sé (3)". No está claro si los 15 de esos grupos cuentan como "no mudados" (y se restarían dos veces) o si solo se restan los átomos ilegibles.
2. "Se muda por su grupo, que es el primero". No se define qué campo de la fila es "el primero" (`grupo` o `segundo_grupo`) ni cómo se ordenan.
3. "retirados_desde_el_inventario" aparece en el YAML, pero el texto no dice si esos átomos se cuentan entre los 162 o se excluyen.
4. "desk/atoms/**/<id>.md" con "El id del término es el id del átomo sin el prefijo 'atom-'". No dice si el nombre de archivo lleva el prefijo `atom-`.
5. "(una línea {:id specir/onto :path "<ruta del paquete onto>"})". No indica dónde está el paquete onto, así que la ruta del lock habría que inventarla.
6. "runs/repro/m3b-ensayo.log". No dice si la ruta es relativa a specIR o a `/tmp`.

## DRY-RUN

- **Lecturas:** el TaskDoc, `m3-grupos.yaml`, `desk/atoms/**/*.md` de deskops (solo lectura), la forma de `tests/test_plugin.py` de kimun-plugin-specir (solo para copiar el formato del lock).
- **Cambios previstos:** crear los tres archivos del repo specIR. En tiempo de ejecución, un proyecto kimun nuevo en `/tmp`, el informe `kimun/specir/migrate-informe.md` dentro de él, y los archivos en `runs/repro/`.
- **Dependencias:** M3a cerrada (clases `specir.onto/*`), binario en `$KIMUN_BIN` o en PATH, checkout de deskops con `git rev-parse HEAD`.
- **Validaciones futuras:**
  - `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=... python -m pytest -q tests/test_migrate.py`
  - `kimun declare read` sobre el proyecto de `/tmp` sin errores, con el conteo comprobado.
  - `git -C .../deskops status` igual que antes del ensayo.

## FUTURO

- Que M3a cierre con sus clases.
- Que JP confirme o cambie la tabla de grupos. Si la cambia, el script se ajusta en una tabla única.
- Que M3c corra la migración real tras el OK de JP.
- Que las personas y las anclas (M1) marquen como implementado lo que hoy queda `por-implementar`.
- Que una persona revise los 27 átomos dudosos del informe.
