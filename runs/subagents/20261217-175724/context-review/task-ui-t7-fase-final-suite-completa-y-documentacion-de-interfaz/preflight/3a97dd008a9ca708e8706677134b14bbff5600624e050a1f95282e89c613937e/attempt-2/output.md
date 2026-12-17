## REFORMULACION

- **Propósito:** cerrar el piloto del modelo de interfaz documentando en `skills/use-specir/SKILL.md` cinco usos desde otro repo, y comprobar que la suite completa pasa.
- **Resultado:** una sección nueva en la skill (matriz con habilitación, ficha, tareas de pantalla, contrato y extracción OpenAPI, con entradas, salidas y un ejemplo con `tests/ux/shop.py`) y una corrida verde de `integrate.suite` en robocop2 sobre el main integrado.
- **Repo:** `specir`, con ejecución en el host robocop2.
- **Límites:** no cambiar `src/` en esta tarea. Cada test fallido genera una tarea hija, y esta no cierra mientras alguna esté abierta. No se saltan tests.

## AMBIGUEDADES

1. "Fuera: cambiar src/" contradice "Esa tarea nueva arregla la causa, aunque esté en src/". No está claro si los fallos en `src/` se corrigen aquí o en las tareas hijas.
2. "tests que fallan por la misma excepción van en una": no define qué significa "la misma excepción" (tipo, mensaje o traceback). Obligaría a inventar el criterio de agrupación.
3. "un ejemplo con los datos de tests/ux/shop.py": no dice qué datos ni qué salida mostrar. Obligaría a elegir el ejemplo.
4. "la extracción desde OpenAPI en src/specir/extract": no nombra la función ni su firma.
5. "con main integrado": no explica cómo se obtiene ese main en robocop2 ni qué integra.
6. "el comando integrate.suite de desk/config.json": no se incluye el contenido del archivo, así que el comando exacto es desconocido.
7. "Cuando cierran todas, se corre la suite de nuevo": no indica qué hacer si vuelve a fallar.

## DRY-RUN

No es un agregado puro: es ejecutable, pero depende de hijos que se crean durante la ejecución.

- **Lecturas previstas:** `skills/use-specir/SKILL.md`, `docs/modelo/README.md`, `src/specir/ux/matrix.py`, `lab.py`, `screen_tasks.py`, `contract.py`, `src/specir/extract`, `tests/ux/shop.py` y `desk/config.json`.
- **Cambios previstos:** una sección nueva en `SKILL.md`; las tareas hijas por fallo quedarían fuera de esta.
- **Dependencias:** t2, t4, t5 y t6 cerradas; acceso a robocop2 con Chrome.
- **Validaciones futuras:** `integrate.suite` en robocop2; nueva corrida tras cerrar todas las hijas.

## FUTURO

- Un humano debe resolver la contradicción sobre `src/` (ambigüedad 1) y fijar el criterio de agrupación de fallos (ambigüedad 2).
- Otro nodo debe ejecutar la suite en robocop2 y crear las tareas hijas por fallo.
