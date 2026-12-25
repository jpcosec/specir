REFORMULACION
- Propósito: que deskops doctor deje de marcar las capacidades 1, 2 y 3 en la regla rule-specir-capability-has-an-acceptance-test, citando sus pruebas de aceptación de graph_ui.
- Resultado: tres MaterializationContractDoc en specir/capabilities y tres RelationDoc accepted_by en specir/edges, creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1, con el mismo patrón de la capacidad 6. Las pruebas de graph_ui deben pasar antes.
- Repo: specir (la validación toca también UIs/graph_ui).
- Límites: no tocar las pruebas de graph_ui ni las capacidades 4 y 5; no implementar nada fuera de los seis archivos nombrados.

AMBIGUEDADES
1. "Igual que la capacidad 6: ... son el modelo." No se incluye el contenido de esos archivos modelo, así que el formato exacto de cuerpo, frontmatter y campos del MaterializationContractDoc y del RelationDoc debe inferirse de la descripción resumida.
2. "Correr las tres pruebas en graph_ui; si una falla, detenerse y reportarlo." No se indica cómo reportar ni a quién; el procedimiento de parada queda sin definir.
3. "Pasan: 11 passed el 2026-12-18." No se aclara si las 11 pruebas son las tres de esta tarea o un total del proyecto, lo que afecta a qué se considera "pasa".
4. "Done When: ... la segunda validación lista solo capacidad-4 y capacidad-5." El comando usa grep -o sobre la salida de deskops doctor; no se describe el formato real de esa salida, así que no se puede confirmar de antemano que el resultado sea exactamente ese.
5. "Igual que la capacidad 6" en Implementation Path frente a "source_atoms [CapabilityDoc:...]": el TaskDoc menciona "source_atoms", pero el contrato de capacidad 6 no está en el input, así que no se puede verificar que el patrón coincida campo por campo.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas: pruebas de graph_ui (tests/e2e_acceptance_diagram_types.py, tests/e2e_acceptance_catalog_category.py, tests/e2e_acceptance_node_document.py); modelos de capacidad 6 en specir/capabilities y specir/edges; CapabilityDocs de las capacidades 1 a 3.
- Cambios previstos: crear seis archivos (tres en specir/capabilities, tres en specir/edges) mediante sldb docs create --store .sldb con SLDB_NO_RESIDENT=1.
- Dependencias: pruebas de graph_ui en verde; deskops disponible; el CapabilityDoc de cada capacidad existente.
- Validaciones futuras: pytest de los tres archivos de graph_ui; deskops doctor --root . filtrado por la regla, comprobando que solo quedan capacidad-4 y capacidad-5.

FUTURO
- Un humano debe decidir si las pruebas de graph_ui fallan y cómo reportarlo.
- Otro nodo o un humano debe confirmar el formato de salida de deskops doctor y el contenido exacto del modelo de la capacidad 6.
- Cierre del task y commit según ritual-closeout.
