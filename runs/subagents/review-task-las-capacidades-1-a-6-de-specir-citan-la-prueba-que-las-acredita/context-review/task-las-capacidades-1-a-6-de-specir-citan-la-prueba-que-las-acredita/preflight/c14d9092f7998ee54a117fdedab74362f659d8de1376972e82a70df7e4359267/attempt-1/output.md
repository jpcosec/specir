## REFORMULACION

- **Propósito:** que specIR deje de dar el error de `rule-specir-capability-has-an-acceptance-test` en las capacidades 1 a 6 de `specir/capabilities`.
- **Resultado:** la capacidad 6 queda acreditada por `UIs/graph_ui/tests/e2e_notation_export.py` mediante un `MaterializationContractDoc` y un `RelationDoc` `accepted_by`. Las capacidades 1 a 5 no se acreditan: reciben por nota de deskops el pedido de una prueba a graph_ui y siguen con el error.
- **Repo:** `specir`, con referencias a `UIs/graph_ui`.
- **Límites:** no se escriben pruebas de graph_ui, no se retira ninguna capacidad y no se esconde el error de las 1 a 5.

## AMBIGUEDADES

1. "cd ../UIs/graph_ui" (Validation) frente a "cd UIs/graph_ui" (Implementation Path). La base de la ruta no está definida, así que hay que elegir el directorio de trabajo.
2. "deskops doctor --root ." figura como validación para cerrar, pero "el doctor no sale limpio, y eso es lo esperado" (Done When). No se sabe si el cierre exige salida limpia o solo que la capacidad 6 desaparezca de la regla.
3. "verificacion: sin_verificar" en el RelationDoc, mientras la prueba debe "pasar en verde" antes de citarla. No dice si el estado cambia tras ejecutarla.
4. "la tarea se detiene y lo reporta": no indica a quién ni por qué canal.
5. "Usa como modelo ... materialization-capacidad-7...": el modelo no se incluye. Los campos no listados quedarían por inventar.
6. "--store .sldb": no dice si la ruta es relativa a `specir/` o a la raíz.
7. Scope nombra "desk/materializations", pero los archivos previstos están en `specir/capabilities/`.
8. "Ver cualquiera de los 8 tipos de diagrama": el número 8 no puede comprobarse con este input.
9. No fija el orden entre crear el RelationDoc, enviar la nota y ejecutar la prueba.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** el modelo capacidad-7; el docstring de `e2e_notation_export.py`; la salida de `deskops doctor`.
- **Cambios previstos:** crear `materialization-capacidad-6-...md` con `sldb docs create`; crear el edge `accepted_by`; enviar la nota con los cinco pedidos a graph_ui.
- **Dependencias:** la prueba de la 6 en verde; `sldb` y `deskops` disponibles; store `.sldb` accesible.
- **Validaciones futuras:** pytest de `e2e_notation_export.py`; `deskops doctor --root .` comprobando que la regla ya no nombra la 6 pero sí la 1 a la 5; confirmar la entrega en el inbox de graph_ui.

## FUTURO

- Un humano resuelve las ambigüedades 1 a 4 (base de rutas, criterio de cierre con doctor, estado de verificación y canal de reporte).
- graph_ui escribe las pruebas de las capacidades 1 a 5, fuera de este encargo.
- Una tarea posterior cita esas pruebas cuando existan.
