**REFORMULACION**
- **Propósito:** dejar cerrada la fase M0 del desk de specIR.
- **Resultado:** ninguna tarea de interfaz abierta y ninguna nota del inbox sin triar, según `deskops list tasks` y `deskops message list`.
- **Repo:** `specir` (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** no crear modelos nuevos ni tocar otros repos.
- **Naturaleza:** es un agregado (`task.aggregate`) y no es ejecutable directamente. Se cumple a través de sus hijos: M0a, M0b, ui T1 a T7 y las notas del inbox.

**AMBIGUEDADES**
1. `"deskops closeout resolved-by"`: no se indica la sintaxis ni los argumentos. Obligaría a inventar los flags.
2. `"sus cuatro notas del 2026-12-16"`: no hay identificadores ni listado. Obligaría a elegir qué notas son esas cuatro.
3. `"la nota de BPMN desde el grafo y la de Hydra"`: no dice si están entre las cuatro o son adicionales. El total de notas sería desconocido.
4. `"responder a deskops con docs/modelo/deskops.md"`: no define qué respuesta ni con qué formato. Obligaría a inventar el contenido.
5. `"redactar las micro de la fase siguiente si faltan"`: no define qué es una "micro", qué fase es la siguiente ni cuándo "faltan". Obligaría a inventar el criterio.
6. `"No queda ninguna tarea ui abierta"`: no aclara si M0a y M0b cuentan. El criterio de "sin triar" tampoco está definido.
7. `"Fuera: modelos nuevos"`: "modelos" puede significar modelos de datos o los "modelos de interfaz" de M0a. Obligaría a elegir una lectura.
8. `"3. ui T7."`: no indica si T7 va después de T1 a T6 o puede ir en paralelo.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** task docs de M0a, M0b y ui T1 a T7; inbox; `docs/modelo/deskops.md`; commits 10a9bd41, c6310974, a365898d, c061876c, 82fdf410 y f14db2a1 en main.
- **Cambios previstos:** M0a y M0b en paralelo. Luego closeout de T1 (tras M0a), T2, T3 y T4, en ese orden por dependencias. T5 y T6 sin orden indicado. Después ui T7. Por último, el inbox: responder, hacer ack de las notas y mover BPMN y Hydra a referencias de M4 antes del ack. Al final, micros de la fase siguiente si faltan.
- **Dependencias:** M0a alimenta a T1. T2 → T3 → T4. T7 consume el cierre de T1 a T6.
- **Validación conjunta:** `deskops list tasks --root .` sin tareas ui abiertas y `deskops message list --root .` sin notas sin triar. Cada closeout debería enlazar su commit y su test.

**FUTURO** (decide otro nodo o un humano)
- Ejecutar M0a, M0b y ui T1 a T7.
- Identificar las notas del inbox y decidir su triaje.
- Redactar el contenido de la respuesta a deskops.
- Elegir la fase siguiente y redactar sus micros.
