## REFORMULACION

- **Propósito:** cerrar el piloto del modelo de interfaz documentando en la skill `use-specir` cinco usos de Python desde otro repo, y verificar la suite completa en robocop2.
- **Resultado:** `skills/use-specir/SKILL.md` con una sección "Modelo de interfaz" (entrada, salida y ejemplo probado por uso) y la suite `integrate.suite` pasando en robocop2 sobre `main` integrado.
- **Repo:** specir. Edición local en `/home/jp/proyectos/SLDB_1/specir`; verificación en `/mnt/ssd/proyectos/SLDB_1/specir` de robocop2.
- **Límites:** no cambiar `src/` en esta tarea. Los fallos de `src/` pasan a tareas nuevas en `depends_on`. No se saltan tests.
- Es ejecutable, no agregado, pero con dependencias condicionales.

## AMBIGUEDADES

1. "el comando que está en la clave integrate.suite de desk/config.json": el input no trae el comando. Si la clave falta, habría que inventarlo.
2. "Cada ejemplo se corre antes de escribirlo": no dice dónde ni con qué entorno. El input indica que aquí specir no está instalado como paquete y mermaid no tiene Chrome, así que habría que inventar cómo correr los ejemplos.
3. "En el checkout de specIR de robocop2": no dice cómo llegar a robocop2 desde este equipo (alias, ssh, etc.).
4. "git pull de main": no indica remoto ni qué hacer si el checkout de robocop2 tiene cambios locales.
5. "Por cada excepción distinta … una tarea nueva con su salida": no fija formato, id ni quién crea la tarea. Habría que inventar la estructura del TaskDoc.
6. "Cuando cierran todas se repite el paso 2, hasta que pase": no fija un límite de iteraciones ni qué hacer ante una excepción irresoluble.

## DRY-RUN

- **Lecturas:** `skills/use-specir/SKILL.md`; `tests/ux/` (build_matrix, build_enablement, build_lab, build_screen_tasks, check_contract); `tests/extract/test_openapi_extraction.py`; `desk/config.json` (clave `integrate.suite`); `docs/modelo/README.md`.
- **Cambios previstos:** solo `SKILL.md`, con una sección nueva de cinco entradas.
- **Validaciones futuras:** correr cada ejemplo antes de escribirlo; en robocop2, `git pull` de `main` y luego el comando `integrate.suite`; por cada excepción distinta, una tarea nueva y su adición a `depends_on`; repetir hasta que pase.
- **Dependencias:** t2, t4, t5 y t6 (en `depends_on`), más las tareas de excepción que aparezcan.

## FUTURO

- Un nodo ejecutor o un humano debe resolver cada excepción de la suite con su tarea de corrección en `src/`.
- Un humano debe decidir cómo acceder a robocop2 y dónde se validan los ejemplos sin Chrome.
- Un humano debe decidir si una excepción irresoluble bloquea el cierre y cuándo se pasa de `draft` a cerrada.
