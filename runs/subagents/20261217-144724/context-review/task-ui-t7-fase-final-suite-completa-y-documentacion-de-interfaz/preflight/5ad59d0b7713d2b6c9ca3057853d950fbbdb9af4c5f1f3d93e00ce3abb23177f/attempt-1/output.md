## REFORMULACION

- **Propósito:** cerrar el piloto del modelo de interfaz. La suite completa necesita Chrome para los tests de mermaid, que este equipo no tiene, así que la corrida se hace en robocop2.
- **Resultado:** la suite completa pasa en robocop2 sobre el main integrado, y `skills/use-specir/SKILL.md` explica cinco usos del modelo desde otro repo.
- **Repo:** specir. Lecturas de referencia: `skills/use-specir/SKILL.md` y `docs/modelo/README.md`. Dependencias: T2, T4, T5 y T6.
- **Límites:** solo se edita SKILL.md y se corre la suite. No se cambia `src/`. No se saltan tests. Los fallos se llevan a tareas nuevas con su salida.

## AMBIGUEDADES

1. "aquí fallan 42 por el ambiente": no se identifica qué tests son. Un ejecutor no sabría si "la suite completa" incluye los 42 o cuáles son.
2. "con el comando integrate.suite de desk/config.json": el input no da el comando ni su contenido. Habría que inventar cómo invocarlo.
3. "con main integrado": no se define qué es el main integrado ni cómo se obtiene en robocop2.
4. "explique cinco usos desde otro repo": la lista nombra seis funciones o grupos (build_matrix, build_enablement, build_lab, build_screen_tasks, check_contract, extracción OpenAPI) y no dice cuáles cuentan como cinco usos.
5. "De cada uno: qué recibe, qué entrega y un ejemplo": no se dan entradas de ejemplo ni datos de demo. Habría que inventar los ejemplos.
6. "Por cada test que falle, una tarea nueva con su salida": no se indica en qué ruta o con qué formato se crean las tareas.
7. "robocop2 sí tiene Chrome": no se dice cómo acceder a robocop2 ni con qué credenciales o ruta de repo.
8. "Fuera: cambiar src/" frente a "No se saltan tests": si un fallo se debe a código de `src/`, el input no dice si el resultado es "fallo registrado" o "pendiente de corregir". Esto afecta el criterio de cierre.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** `skills/use-specir/SKILL.md`, `docs/modelo/README.md`, firmas en `src/specir/ux/matrix.py`, `lab.py`, `screen_tasks.py`, `contract.py` y `src/specir/extract`, y `desk/config.json` para localizar `integrate.suite`.
- **Cambios previstos:** una sección nueva en SKILL.md con los cinco usos (entrada, salida, ejemplo por cada uno).
- **Dependencias:** T2, T4, T5 y T6 cerradas; robocop2 con Chrome y main integrado disponible.
- **Ejecución futura:** en robocop2, lanzar `integrate.suite`, agrupar fallos por excepción y crear una tarea por grupo con su salida.
- **Validaciones futuras:** la suite completa pasa en robocop2 sobre el main integrado, y SKILL.md explica los cinco usos.

## FUTURO

- Un humano decide si el main integrado se considera válido para la corrida.
- Un nodo posterior crea las tareas de fallo y decide cómo se corrigen.
- Un humano decide si los fallos de `src/` se corrigen en esta tarea, aunque el alcance la excluya, o en otra.
- Un humano confirma el acceso y la configuración de robocop2 si no está documentada.
