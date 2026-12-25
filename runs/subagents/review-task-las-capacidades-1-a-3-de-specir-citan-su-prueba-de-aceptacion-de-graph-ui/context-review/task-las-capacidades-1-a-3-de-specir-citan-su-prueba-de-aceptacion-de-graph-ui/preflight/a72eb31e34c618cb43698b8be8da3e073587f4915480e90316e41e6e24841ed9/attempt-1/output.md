## REFORMULACION

- **Propósito:** que `deskops doctor` deje de marcar las capacidades 1, 2 y 3 de specIR por falta de prueba de aceptación, citando las pruebas que graph_ui ya escribió.
- **Resultado:** tres materializaciones en `specir/capabilities` y tres RelationDoc `accepted_by` en `specir/edges`. Tras el cambio, el doctor solo marca las capacidades 4 y 5.
- **Repo:** `specir` (escritura). `graph_ui` solo para ejecutar sus tres pruebas.
- **Límites:** no modificar las pruebas de graph_ui ni tocar las capacidades 4 y 5. Crear los documentos con `sldb docs create --store .sldb` y `SLDB_NO_RESIDENT=1`. Si una prueba falla, detenerse y reportarlo.

## AMBIGUEDADES

1. **Cuerpo de las materializaciones.** Cita: "materialización specir/capabilities/materialization-capacidad-1-ver-los-8-tipos-de-diagrama.md (id ..., source_atoms ..., tags [system:ir, topic:capacidades])". El input define el frontmatter, pero no el texto. Para escribirlo habría que inventar la descripción de la prueba.
2. **Formato de los RelationDoc.** Cita: "todos creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1". No indica cómo pasar `attributes {origen: declarado, verificacion: sin_verificar}` por la CLI ni si `title` va como flag o dentro del cuerpo.
3. **Salida de `deskops doctor`.** Cita: `grep -o "rule-specir-capability-has-an-acceptance-test[^}]*capacidad-[0-9]"`. El patrón supone un delimitador `}` en la salida, pero el input no muestra ese formato. Sin él, no se puede confirmar que la validación da "solo capacidad-4 y capacidad-5".
4. **Modelo de la capacidad 6.** Cita: "Igual que la capacidad 6: ... son el modelo". Los archivos de la 6 y los CapabilityDoc `capacidad-1` a `capacidad-3` no están en el input. Habría que leerlos del repo, fuera de lo explícito, para confirmar que existen.

## DRY-RUN

Así lo ejecutaría un ejecutor futuro, sin ejecutar nada ahora:

- **Lecturas:** los archivos de la capacidad 6 como modelo, y los CapabilityDoc de 1 a 3.
- **Validación previa:** correr las tres pruebas de graph_ui. Si una falla, parar.
- **Cambios previstos:** tres archivos en `specir/capabilities/` y tres en `specir/edges/`, creados con `sldb docs create`.
- **Dependencias:** pruebas de graph_ui en verde, existencia de los CapabilityDoc y del modelo de la 6.
- **Validaciones futuras:** los dos comandos de la sección Validation. El criterio de cierre es que el grep devuelva solo `capacidad-4` y `capacidad-5`.

## FUTURO

- Un nodo ejecutor debe escribir los cuerpos de las materializaciones, resolviendo la ambigüedad 1, y decidir el formato de la CLI de la 2.
- Un humano debe decidir si el formato de salida del doctor (ambigüedad 3) es suficiente para dar la validación por buena.
- Un humano debe cerrar la tarea y pasarla de `draft` a su estado final.
