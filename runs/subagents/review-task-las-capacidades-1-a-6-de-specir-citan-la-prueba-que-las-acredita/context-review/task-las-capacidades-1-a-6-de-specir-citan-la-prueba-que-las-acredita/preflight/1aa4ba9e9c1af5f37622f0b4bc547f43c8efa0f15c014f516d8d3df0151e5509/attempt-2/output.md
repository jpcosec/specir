## REFORMULACION
- **Propósito:** que las capacidades 1 a 6 de specIR citen una prueba de aceptación (`accepted_by` hacia un MaterializationContractDoc), para cumplir la regla `rule-specir-capability-has-an-acceptance-test`.
- **Resultado:** para la capacidad 6, una materialización `target_kind: test` apuntando a `tests/e2e_notation_export.py` y un RelationDoc `accepted_by`. Para las capacidades 1 a 5, una nota a graph_ui pidiendo sus pruebas. Cierre cuando `deskops doctor` deja de marcar la 6.
- **Repo:** specir (SLDB_1), con `desk/materializations` y `specir/edges`. Validación: `deskops doctor --root .`.
- **Límites:** no escribe pruebas de graph_ui y no inventa pruebas para 1 a 5.

## AMBIGUEDADES
1. Cita: "Esta tarea no inventa pruebas" frente a "Cada una de las seis capacidades tiene su prueba de aceptación citada, o se retira con su motivo." No dice si retirar 1 a 5 es una opción válida ni cuándo. Obligaría a decidir entre retirarlas o dejarlas pendientes.
2. Cita: "con su título y lo que hoy se parece". El input solo describe lo que se parece para las capacidades 2 y 5. Los títulos de 1, 3 y 4 no aparecen. Obligaría a inventar el contenido del mensaje.
3. Cita: "escrito como specir/edges/capacidad-7-...-accepted-by.md, que es el modelo". No se dan los campos del RelationDoc (origen, destino, tipo). Obligaría a inferirlos de un archivo que no está en el input.
4. Cita: "Validation: deskops doctor --root ." frente a "deskops doctor ya no da ... para la capacidad 6". Doctor seguirá fallando por 1 a 5. No está claro si la validación exige salida limpia o solo la ausencia del código para la 6.
5. Cita: "creada con deskops add materialization". No se indica el nombre del archivo ni el identificador del doc en `desk/materializations`.
6. Cita: "hace lo que dice". No se indica si la prueba de la 6 debe estar en verde antes de citarla.

## DRY-RUN
Ejecutor hipotético, sin ejecutar nada:
- **Lecturas:** `specir/capabilities` (1 a 6), `specir/edges` (modelo capacidad-7), `tests/e2e_notation_export.py`, y el output de `deskops doctor`.
- **Cambios previstos:** crear la materialización de la 6 con `deskops add materialization`; crear el RelationDoc `accepted_by` de la 6; enviar `deskops message send --to graph_ui --kind suggestion` con el pedido de 1 a 5.
- **Dependencias:** CLI `deskops`, acceso al inbox de graph_ui, y que el archivo de test exista.
- **Validaciones futuras:** `deskops doctor --root .` y comprobación de que la regla ya no aparece para la 6.

## FUTURO
- Decidir si 1 a 5 se retiran (con motivo) o quedan pendientes hasta la respuesta de graph_ui.
- Redactar el contenido del mensaje, incluidos los títulos de 1, 3 y 4 (lo decide un humano o el nodo de redacción).
- Decidir si `deskops doctor` debe salir limpio globalmente o solo sin el código de la 6.
- Confirmar si la prueba de la 6 debe estar en verde antes de citarla.
