## REFORMULACION

- **Propósito:** que specIR reciba la nota de cierre que deskops envía al cerrar una tarea (contrato de M6) y registre en kimun la verificación de los elementos del spec que esa tarea implementa.
- **Resultado:** el comando `specir closeout-notice <nota> --project <dir> [--repo nombre=ruta]`. Valida que la nota tenga exactamente cinco claves (task, commit, tests, materializations, implements). Comprueba commit y tests con `git cat-file -e`. Por cada elemento válido declara en kimun `verified-at`, la evidencia (`prov/Entity`) y el cierre (`prov/Activity`). Imprime un Report y sale con 0, 1 o 2. Incluye `src/specir/closeout_notice.py`, el comando en `cli.py`, `docs/modelo/aviso-de-cierre.md` y `tests/test_closeout_notice.py`.
- **Repo:** specir.
- **Límites:** no toca deskops, no hace el ack y no incluye la prueba de punta a punta (M6b). Sin mocks, con kimun real.

## AMBIGUEDADES

1. "y skip si no está" (tests): el pill dice "Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo". Omitir o detenerse son respuestas distintas; obligaría a elegir una.
2. "se resuelve con desk/registry/repo-*.md de deskops, como hace closeout": ni el formato de esos archivos ni `closeout` están en el input. Obligaría a inventar el parseo.
3. "un sha local del repo de la tarea": no se define qué checkout es "el repo de la tarea" si no hay `--repo`.
4. "<hash corto de la ruta y el sha>": no se fija algoritmo ni longitud.
5. "el contrato del aviso de cierre" (decisiones.md): no se incluye ese texto. Los tipos de cada clave (forma de `tests`, `implements`, `materializations`) quedan sin definir.
6. "sale con 0 si declaró al menos uno y no hubo rechazos, 1 si hubo rechazos": una nota con `implements` vacío no cae en ningún caso. Obligaría a inventar el código de salida.
7. "verified-at ... <sha>" con un test en `repo-<name>`: no se dice si el sha es el de la tarea o el del repo externo.
8. "declara": no dice si repetir la misma nota duplica las declaraciones o si un `verified-at` previo con otro sha se sustituye o entra en conflicto.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** la nota (frontmatter y cuerpo YAML); los `repo-*.md` del registro de deskops; `kimun declare read --format json` del proyecto; `git cat-file -e` en cada checkout; `scripts/migrate.sh` y `tests/test_migrate.py` como referencia de forma.
- **Cambios previstos:** crear `closeout_notice.py`, `docs/modelo/aviso-de-cierre.md` y `tests/test_closeout_notice.py`; añadir el subcomando a `cli.py`; declaraciones en `kimun/specir/spec.clj` por cada elemento válido.
- **Dependencias:** binario kimun (`KIMUN_BIN` o `<SPECIR_WORKSPACE>/../kimun/bin/kimun`), git, click, un proyecto kimun con `specir.spec` y el registro de deskops.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice.py`, con los casos: nota buena, test ausente (rechazo con motivo), elemento inexistente y clave de más (exit 2).

## FUTURO

- Decidir las ocho respuestas de AMBIGUEDADES (decisión humana).
- Ejecutar el ack con `deskops message ack` usando el texto del Report (quien corre el comando).
- M6b: prueba de punta a punta con el deskops real.
