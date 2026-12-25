REFORMULACION
- Propósito: que specIR cite la prueba de aceptación de graph_ui para la capacidad 4 (anotar un diagrama o un nodo), de modo que deskops doctor deje de marcarla en rule-specir-capability-has-an-acceptance-test.
- Resultado: una materialización en specir/capabilities y un RelationDoc accepted_by en specir/edges, creados con sldb, y la prueba tests/e2e_acceptance_annotate.py pasando en graph_ui.
- Repo: specir (SLDB_1), con la prueba ubicada en UIs/graph_ui.
- Límites: solo se crean dos documentos en specir; la prueba de graph_ui y la capacidad 5 quedan fuera. La tarea no modifica la prueba.

AMBIGUEDADES
1. "Igual que la capacidad 1: ... son el modelo, campo por campo." Cita: "Igual que la capacidad 1". Para copiar campos hay que inferir cuáles de los del modelo son específicos de la capacidad 1 y cuáles genéricos; el encargo no lo distingue.
2. "Si falla, detenerse y reportarlo." Cita: "Correr la prueba en graph_ui; si falla, detenerse y reportarlo." No define el formato del reporte ni a quién se entrega, así que habría que inventarlo.
3. "Fuera: la prueba de graph_ui y la capacidad 5." Cita: "Fuera: la prueba de graph_ui y la capacidad 5." Si la prueba no existe en el archivo indicado, no está claro si la tarea debe crearla o solo fallar; el encargo la trata como externa.
4. "No queda ninguna marcada." Cita: "No queda ninguna marcada." El Goal dice que la capacidad 5 deja de marcarse, pero la validación busca "capacidad-[0-9]" en general; no queda claro si la capacidad 4 también debe dejar de aparecer, lo que cambia el criterio de cierre.
5. "attributes como JSON". Cita: "attributes como JSON {"origen": "declarado", "verificacion": "sin_verificar"}". No dice si "sin_verificar" debe actualizarse tras la prueba; el paso 0 la pasa, pero el campo queda fijo.

DRY-RUN
- Lecturas: los dos modelos de la capacidad 1 en specir; el CapabilityDoc de capacidad-4; la estructura de tests/e2e_acceptance_annotate.py en graph_ui.
- Cambios previstos: crear specir/capabilities/materialization-capacidad-4-anotar-un-diagrama-o-un-nodo.md y specir/edges/capacidad-4-anotar-un-diagrama-o-un-nodo-accepted-by.md con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1.
- Dependencias: que graph_ui exista en la ruta indicada, que pytest esté disponible y que la prueba de la capacidad 4 esté escrita y pase (la nota de graph_ui menciona la capacidad 5, no la 4).
- Validaciones futuras: pytest -q tests/e2e_acceptance_annotate.py en graph_ui; luego deskops doctor --root . filtrado, comprobando que no aparece ninguna capacidad marcada.

FUTURO
- Un nodo ejecutor debe correr la prueba y crear los documentos.
- Un humano debe confirmar si la prueba de la capacidad 4 existe realmente, dado que la nota de graph_ui menciona la capacidad 5.
- Un humano debe decidir si la tarea también corrige la prueba si no pasa.
