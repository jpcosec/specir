## REFORMULACION

- **Propósito:** al cerrar una tarea en deskops, specIR comprueba documentos y pruebas, ancla el elemento y cambia su estado.
- **Resultado:** cerrar una tarea de prueba deja el elemento implementado y anclado, o deja un motivo de por qué no.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`). El código de deskops queda fuera.
- **Límites:** el contrato del aviso se acuerda con deskops por su inbox. No se activa sin sus micro redactadas, con pills y revisadas con `deskops review`. Depende de `task-mc-m1-estado-del-spec-y-anclas`.
- **Tipo:** `task.aggregate`, no ejecutable. Se cumple por sus hijos:
  - `task-mc-m6a`: comprueba el aviso y declara en kimun la verificación del elemento.
  - `task-mc-m6b`: prueba de punta a punta del aviso hacia kimun.
  - Transferencia: el input no la describe. Por los títulos, m6a produciría la declaración de verificación que m6b probaría de extremo a extremo.
  - Validación conjunta: `tests/test_closeout_notice_e2e.py` y `tests/test_closeout_notice.py`, más la prueba con un desk de ejemplo.

## AMBIGUEDADES

1. "al terminar la tarea deskops avisa": el formato, canal y payload del aviso no aparecen. Obligaría a inventar el contrato.
2. "acordado con deskops por su inbox": ese acuerdo no está en el input.
3. "Sus micro se redactan al cerrar mc-f5": no se define qué micro ni qué es mc-f5. Tampoco se sabe si mc-f5 está cerrado.
4. "el aviso dispara la puerta que define M1f": M1f no se define en el input.
5. "cambia el estado": no se dice qué estados existen ni cuál es el destino.
6. "prueba de punta a punta con un desk de ejemplo": no se identifica el desk.
7. "o un motivo de por qué no": no se fija formato ni criterio de "anclado".
8. Las referencias `60fad14e` y `50f57009` no se explican.
9. La transferencia entre m6a y m6b se infiere solo de los títulos.

## DRY-RUN

Hipotético, sin ejecutar nada:
- **Lecturas:** esta tarea, `desk/drawer/plans/modelo-coherente/README.md` (sección Microtareas), `desk/materializations/materialization-aviso-de-cierre-de-punta-a-punta.md`, los dos tests citados y las tareas hijas.
- **Cambios previstos:** comprobación de documentos y pruebas del lado de specIR, anclaje del elemento y cambio de estado. Ninguno está especificado todavía.
- **Dependencias:** m1 (estado y anclas), mc-f5 (micro), M1f (puerta), contrato con deskops.
- **Validaciones futuras:** los dos tests, la prueba de punta a punta con un desk de ejemplo y la comprobación de que el elemento queda implementado y anclado, o con motivo.

## FUTURO

- Que deskops y specIR acuerden el contrato del aviso.
- Que un humano defina los estados del spec y la puerta M1f.
- Que se redacten, revisen y aprueben las micro tras cerrar mc-f5.
- Que se elija el desk de ejemplo.
- Que se ejecuten m6a y m6b.
