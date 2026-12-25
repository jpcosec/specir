REFORMULACION
- Propósito: que al cerrar una tarea de deskops, este emita un aviso y specIR compruebe documentos y pruebas, ancle el elemento del spec que implementa y cambie su estado.
- Resultado: cerrar una tarea de prueba deja el elemento implementado y anclado, o registra el motivo de por qué no.
- Repo: specir (el TaskDoc lo ubica en desk/tasks/ del workspace; las referencias apuntan a tests/ y desk/materializations/).
- Límites: contrato del aviso acordado con deskops por su inbox y lado specIR (comprobación de documentos y pruebas). Fuera: código de deskops. Depende de task-mc-m1 (estado del spec y anclas). Sus microtareas se redactan al cerrar mc-f5 y no se activa sin ellas, con pills y revisión con `deskops review`.

AMBIGUEDADES
1. "Sus micro se redactan al cerrar mc-f5": no se sabe si mc-f5 ya está cerrada; el TaskDoc no lo dice. Obligaría a inventar el estado de la puerta.
2. "No se activa sin sus micro redactadas, con sus pills y revisadas con deskops review": no está claro si "revisadas" significa aprobadas o solo ejecutadas. Obligaría a inventar el criterio de paso.
3. "prueba de punta a punta con un desk de ejemplo": no se nombra el desk de ejemplo ni su ubicación. Obligaría a inventarlo.
4. "o un motivo de por qué no": no se define el formato ni el destino del motivo cuando el elemento no queda anclado. Obligaría a inventar el contrato.
5. "El desglose previsto está en desk/drawer/plans/modelo-coherente/README.md": ese archivo no está en el input. No se puede verificar su contenido.
6. El campo `status: draft` con `current_node: ritual-execution` y `history: []` no indica si la tarea está activa. Obligaría a inventar si puede ejecutarse.
7. Las referencias 60fad14e y 50f57009 no se explican. Obligaría a inventar qué son.

DRY-RUN
- Lecturas previstas: el TaskDoc, ritual-execution, ritual-testing y ritual-closeout; tests/test_closeout_notice.py y tests/test_closeout_notice_e2e.py; desk/materializations/materialization-aviso-de-cierre-de-punta-a-punta.md; y el README de plans/modelo-coherente (no incluido en el input).
- Cambios previstos: ninguno ejecutado. Un ejecutor futuro tocaría la comprobación de documentos y pruebas del lado specIR, sin tocar código de deskops.
- Dependencias: task-mc-m1 debe estar cerrada; las micro de mc-f5 deben existir con pills y revisión.
- Validaciones futuras: prueba de punta a punta con un desk de ejemplo, que el elemento quede implementado y anclado o con motivo registrado.

FUTURO
- Redactar las microtareas de deskops al cerrar mc-f5 (lo produce otro nodo o decide un humano).
- Decidir si mc-f5 está cerrada y si la puerta M1f puede activarse.
- Elegir o crear el desk de ejemplo para la prueba de punta a punta.
- Definir el contrato del aviso con deskops (acordado por su inbox, según el TaskDoc).
