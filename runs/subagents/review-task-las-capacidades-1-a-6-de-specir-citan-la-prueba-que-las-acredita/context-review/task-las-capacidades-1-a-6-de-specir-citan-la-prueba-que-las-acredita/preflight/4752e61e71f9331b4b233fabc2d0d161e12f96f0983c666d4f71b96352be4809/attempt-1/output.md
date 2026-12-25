**REFORMULACION**
- **Propósito:** que `deskops doctor` deje de marcar la regla `rule-specir-capability-has-an-acceptance-test` en la capacidad 6 de specIR, citando una prueba real de graph_ui.
- **Resultado:** una MaterializationContractDoc para la capacidad 6 que apunta a `UIs/graph_ui/tests/e2e_notation_export.py`, un RelationDoc `accepted_by` con `verificacion: sin_verificar`, y una nota al inbox de graph_ui que pide pruebas de aceptación para las capacidades 1 a 5.
- **Repo:** `/home/jp/proyectos/SLDB_1/specir` (store `.sldb`). Las pruebas viven en `UIs/graph_ui`.
- **Límites:** no escribe pruebas de graph_ui, no retira las capacidades 1 a 5 y no verifica el RelationDoc. Si la prueba no pasa, la tarea se detiene.

**AMBIGUEDADES**
1. "Se tocan dos archivos de specIR" no dice si `sldb docs create` escribe los `.md` en esas rutas o solo en el store, ni si los archivos ya existen (aparecen en `files:` del frontmatter). Obligaría a inventar la ruta de escritura.
2. `target_identity: graph_ui:tests/e2e_notation_export.py`: el input no define el formato de `target_identity`. Obligaría a suponer que el prefijo `graph_ui:` es válido.
3. La validación `grep -o "rule-specir-capability-has-an-acceptance-test[^}]*capacidad-[0-9]"` asume que la salida de `deskops doctor` usa llaves `}`. El input no muestra ese formato, así que no se puede juzgar "no lista capacidad-6" con certeza.
4. "Si la prueba no pasa, la tarea se detiene en su informe de cierre": no define qué es ese informe ni si la nota a graph_ui se envía en ese caso.
5. "specIR la citará como se citó la 6": el mecanismo para citar las pruebas futuras no está descrito. Obligaría a inventar si hay que crear nuevos docs.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** el task; `materialization-capacidad-7-...md` como modelo; `materialization-capacidad-6-...md` y `...accepted-by.md`, si existen; el docstring de `e2e_notation_export.py`.
- **Cambios previstos:** crear la MaterializationContractDoc con los campos listados; crear el RelationDoc `accepted_by` con sus atributos; enviar la nota a graph_ui con los cinco títulos.
- **Dependencias:** pytest en verde antes de cualquier escritura (es el primer paso del orden); `sldb` y `deskops` disponibles en el repo; inbox de graph_ui accesible.
- **Validaciones futuras:** `pytest -q tests/e2e_notation_export.py`; luego `deskops doctor` filtrado, esperando capacidad-1 a 5 presentes y capacidad-6 ausente.

**FUTURO**
- Escribir las pruebas de aceptación de las capacidades 1 a 5 (graph_ui, fuera de alcance).
- Verificar el RelationDoc (`verificacion: sin_verificar`), trabajo de M1 en kimun.
- Responder a la nota en graph_ui.
- Decidir qué hacer si la prueba de la 6 falla.
