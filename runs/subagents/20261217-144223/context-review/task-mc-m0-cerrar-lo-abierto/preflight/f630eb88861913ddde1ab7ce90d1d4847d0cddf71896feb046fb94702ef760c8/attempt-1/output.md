## REFORMULACION

- **Propósito:** dejar el desk de specIR sin tareas de interfaz integradas pendientes de cierre y sin notas del inbox sin triar.
- **Resultado:** cerrar ui T1 a T6 (ya en main, merge 106d42e0), M0a, M0b y ui T7; y atender seis notas del inbox.
- **Repo:** specir.
- **Límites:** sin modelos nuevos ni cambios en otros repos.
- **Tipo:** `task.aggregate`, no ejecutable directamente. Sus hijos:
  - **M0a** → T1 (T1 declara que va después de M0a).
  - **M0b** es paralelo a M0a, sin archivos compartidos.
  - **T1→T6** se cierran con `deskops closeout`, cada una con su sha y test.
  - **T2, T4, T5, T6** → **ui T7** (dependencia declarada).
  - **Inbox:** cuatro notas van a ack directo; dos (173153 y 111336) se resumen en references/scope de M4 y luego se hace ack. Se transfiere el contenido, no la nota.
  - **Validación conjunta:** `deskops list tasks` y `deskops message list`.

## AMBIGUEDADES

1. "Las tareas T1 a T6 de interfaz ya están en main y siguen abiertas": no aclara si T1 debe esperar a M0a, porque Implementation Path dice "después de M0a". Obliga a decidir si la dependencia es real.
2. "en ese orden por sus dependencias": solo T7 declara dependencias; el orden de T2 a T6 no está especificado.
3. "su contenido se resume en el campo references y scope de M4": no se identifica el id ni el archivo de M4.
4. "una nota que resume docs/modelo/deskops.md": no define qué resumir ni su extensión.
5. "--test <test>" queda sin valor para M0a, M0b y T7. Para M0b, "la suite del plugin de kimun cuenta como evidencia" no dice qué comando ni resultado.
6. "deskops message list muestra cero notas de las seis": no está claro si se refiere a cero de esas seis o a cero notas en total.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** este TaskDoc, `docs/modelo/deskops.md`, lista de notas del inbox, estado de M0a, M0b, ui T1 a T7 y la tarea M4 (sin id).
- **Cambios previstos:**
  - `deskops closeout resolved-by` para T1 a T6 con sus refs y tests.
  - Cierre de M0a, M0b y T7, con evidencia por definir.
  - Una nota a deskops con el resumen.
  - `deskops message ack` de 20261216-213816, 20261216-221118, 20261216-221923 y 20261216-221935.
  - Actualizar references/scope de M4 para 173153 y 111336, luego ack.
- **Dependencias:** M0a antes de T1; T2, T4, T5 y T6 antes de T7; M4 existente.
- **Validaciones futuras:** `deskops list tasks --root .` y `deskops message list --root .`.

## FUTURO

- Un humano debe asignar el id de M4 y aprobar el contenido del resumen de deskops.md.
- Un ejecutor debe decidir si los tests de T1 a T6 se corren antes del closeout o solo se citan.
- La evidencia de cierre para M0a, M0b y T7 debe definirla quien planifique, no el ejecutor.
