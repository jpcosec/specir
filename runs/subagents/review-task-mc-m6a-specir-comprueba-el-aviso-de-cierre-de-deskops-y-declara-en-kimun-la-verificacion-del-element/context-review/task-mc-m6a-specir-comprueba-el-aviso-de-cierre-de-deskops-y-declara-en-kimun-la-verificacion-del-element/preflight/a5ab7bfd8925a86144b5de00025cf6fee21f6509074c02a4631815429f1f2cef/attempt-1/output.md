REFORMULACION
- Propósito: que specIR, al recibir la nota de cierre que deskops envía al terminar una tarea, compruebe el commit y los tests declarados y registre en kimun la verificación de cada elemento de `implements` (verified-at, evidencia con PROV y cierre).
- Resultado: comando `specir closeout-notice <nota> --project <dir> [--repo nombre=ruta]` más módulo `closeout_notice.py`, `docs/modelo/aviso-de-cierre.md` y `tests/test_closeout_notice.py`. Imprime un Report con declarados y rechazos, y sale con 0, 1 o 2 según el caso.
- Repo: specir (`/home/jp/proyectos/SLDB_1/specir`).
- Límites: no toca deskops, no hace el ack (lo hace quien ejecute el comando), no hace la prueba punta a punta (M6b). Validación: `pytest -q tests/test_closeout_notice.py` con kimun real o skip.

AMBIGUEDADES
1. "commit puede ser un sha local del repo de la tarea o repo-<name>:<sha>". No se indica cómo se determina el "repo de la tarea" cuando el sha es local (¿cwd, `--project`, o un `--repo` sin nombre?). Obligaría a inventar la resolución por defecto.
2. "repos mapea un nombre a su checkout. Lo da el llamador; por defecto se resuelve con desk/registry/repo-*.md de deskops, como hace closeout". No especifica el formato de esos ficheros de registro ni qué campo contiene la ruta; obligaría a inventar el parser.
3. "Se comprueba con kimun declare read --format json, como hace migrate.sh --spec". No se indica la forma exacta del JSON ni cómo mapear "sujeto de alguna proposición del contexto specir.spec" a partir de él; obligaría a suponer el esquema.
4. "<ev> = evidence-<hash corto de la ruta y el sha>". No se define la longitud del hash ni el algoritmo; obligaría a elegirlos.
5. "kimun declare add --to kimun/specir/spec.clj --context specir.spec". No se dice qué pasa si el elemento ya tiene un verified-at previo (¿se acumula, se reemplaza o se rechaza?); obligaría a inventar la política de re-declaración.
6. "Si falta alguna o sobra otra, ValueError con el nombre". No está claro si se listan todas las claves faltantes/sobrantes o solo la primera; obligaría a decidir el formato del mensaje.
7. "KIMUN_BIN o el de <SPECIR_WORKSPACE>/../kimun/bin/kimun, como _kimun_bin en tests/test_migrate.py". No se indica el orden de precedencia ni la variable `SPECIR_WORKSPACE` concreta; el texto remite a un archivo que no está en el input.
8. "commit: git cat-file -e <sha>^{commit}" frente a "tests: git cat-file -e <sha>:<ruta>". No se aclara qué sha usa un test de repo-<name>:<ruta> cuando el commit viene de otro repo; obligaría a asumir que comparten sha.

DRY-RUN
Hipotético, sin ejecutar:
- Lecturas: nota de inbox (frontmatter + YAML del cuerpo); `desk/registry/repo-*.md` de deskops si no se pasa `--repo`; `desk/drawer/plans/modelo-coherente/decisiones.md` como referencia del contrato; `scripts/migrate.sh` y `tests/test_migrate.py` como forma de llamada a kimun.
- Cambios previstos: crear `src/specir/closeout_notice.py`, `docs/modelo/aviso-de-cierre.md`, `tests/test_closeout_notice.py`; editar `src/specir/cli.py` para añadir el subcomando.
- Flujo: `read_notice` valida las cinco claves; `check_and_declare` comprueba commit y tests con `git cat-file`, consulta `kimun declare read --format json` para existencia de cada elemento, y para los válidos emite `kimun declare add` con el bloque `(do ...)` de verified-at, evidencia (PROV) y cierre.
- Dependencias: git, binario kimun, checkout de cada repo, plan de deskops.
- Validaciones futuras: `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice.py`, con los cuatro casos definidos (nota buena, test ausente, elemento inexistente, clave de más).

FUTURO
- Decidir el formato del registro de repos de deskops y la resolución de sha local (ambigüedades 1 y 2).
- Decidir la política de re-declaración de verified-at (ambigüedad 5).
- Ejecutar el ack con el CLI de deskops a partir de la salida del comando (lo decide quien corre el comando).
- Prueba punta a punta con deskops real (M6b).
