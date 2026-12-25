## REFORMULACION

- **Propósito:** que los 42 átomos propios de specIR (`desk/atoms`) tengan grupo asignado y puedan mudarse a kimun con `migrate.sh`, junto con los 162 de deskops, sin pisar ids.
- **Resultado:** `m3-grupos-specir.yaml` con una fila o un id en `de_proceso` por cada átomo; `migrate.sh` con `--origen <nombre>` (por defecto `deskops`) y `--deskops` como alias de `--checkout`; un test de prefijo y choque de ids; un ensayo en `/tmp/m3e-ensayo` con log e informe.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** no muda repos reales, no toca nodos del spec ni la ontología. Todo se ensaya sobre copias.

## AMBIGUEDADES

1. "con el mismo formato y los mismos grupos que m3-grupos.yaml": el contenido de `m3-grupos.yaml` no se incluye. Obligaría a inventar la estructura de filas.
2. "Las definiciones de cada grupo están en el inventario de deskops … sección 2 … sección 3" y "cuenta lo que el átomo es en términos del W3C (decisiones.md)": ni el inventario ni `decisiones.md` se incluyen. Obligaría a inventar los criterios de clasificación.
3. "Si un átomo admite dos grupos, lleva segundo_grupo y duda": no dice cuándo un átomo "admite dos grupos". Obligaría a fijar el umbral.
4. "no sé": no dice qué lo activa ni si cuenta en el conteo final.
5. "--deskops … queda como alias de --checkout": `--checkout` no aparece como flag existente ni nuevo. No dice cómo se pasa el checkout de specIR.
6. "un ensayo sobre una copia": no dice qué checkout se copia ni en qué repo viven `runs/repro/…`.
7. "147 de deskops más los de specIR …": el 147 no se deriva del input (162 menos 15 de proceso no está escrito). No dice si los `de_proceso` de specIR también se excluyen.
8. "Un id que ya exista … no se pisa": no define si el choque se mide por id plano o por id con prefijo `<nombre>`. Con prefijo nunca hay choque, así que la regla queda vacía.
9. `KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun` frente a la memoria "usar bin/kimun del repo": no está claro cuál es el binario correcto.

## DRY-RUN

- **Lecturas:** la tarea; `m3-grupos.yaml` y `decisiones.md`; `inventario.md` (§2 y §3); los 42 archivos de `desk/atoms` de specir (solo lectura); `scripts/migrate.sh`, `docs/modelo/migrate.md` y `tests/test_migrate.py`.
- **Cambios previstos:** crear `m3-grupos-specir.yaml`; editar `migrate.sh` (`--origen`, prefijo `<nombre>.atoms/<id>`, identificador `<nombre>:desk/atoms/<ruta>@<sha>`, alias `--deskops`, choque a "no mudados"); actualizar `docs/modelo/migrate.md`; añadir un caso en `tests/test_migrate.py`.
- **Dependencias:** M3b y M3d cerrados (lista de deskops disponible); binario de kimun accesible; proyecto `/tmp/m3e-ensayo` nuevo.
- **Validaciones futuras:** `pytest` con `PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1`; ensayo con deskops y luego specir (`--origen specir`); `kimun declare read` sin errores en el log; conteos del informe por clase; `git status` de ambos checkouts sin cambios en `desk/atoms`.

## FUTURO

- Un ejecutor produce el yaml, el código, el test, el log y el informe.
- JP decide los átomos ambiguos (`segundo_grupo`, "no sé") y si los `de_proceso` de specIR salen del conteo.
- JP decide si el choque se mide por id plano o por id con prefijo.
- JP confirma qué binario de kimun usar y en qué repo viven los `runs/repro`.
