## REFORMULACION

- **Propósito:** que specIR cite la prueba de aceptación de graph_ui para la capacidad 5 (editar desde el diagrama), como ya hace con las capacidades 1, 2, 3 y 6, para que `deskops doctor` deje de marcarla.
- **Resultado:** una materialización en `specir/capabilities` y un RelationDoc `accepted_by` en `specir/edges`. Tras crearlos, el doctor marca solo la capacidad 4.
- **Repo:** specir (directorio de trabajo). La prueba se corre en `UIs/graph_ui`.
- **Límites:** no se modifica la prueba de graph_ui ni la capacidad 4. Si la prueba falla, se detiene y se reporta.

## AMBIGUEDADES

1. "Igual que la capacidad 1: ... son el modelo, campo por campo." Los archivos modelo no están en el input, así que los campos exactos habría que suponerlos.
2. references: "88c42d3e" frente a Rationale: "graph_ui 8e487eb". No está claro cuál es el commit de referencia correcto, ni si `88c42d3e` apunta a la prueba.
3. Rationale: "Pasa: 2 passed el 2026-12-18." Es una afirmación no verificable desde el input. Obliga a suponer que sigue vigente, aunque el paso 0 pide volver a correrla.
4. Validación 2: el grep asume que la línea de `deskops doctor` contiene `}`. El input no muestra el formato real de salida.

## DRY-RUN

- **Lecturas (hipotéticas):** la tarea; los docs de capacidad-1 como modelo; el CapabilityDoc `capacidad-5-editar-desde-el-diagrama`; la existencia de `tests/e2e_acceptance_edit_from_diagram.py` en graph_ui.
- **Cambios previstos:** crear la materialización (paso 1) y el RelationDoc con `attributes` JSON (paso 2), usando `sldb docs create --store .sldb` con `SLDB_NO_RESIDENT=1`.
- **Dependencias:** pytest y entorno Python en graph_ui; CLI `sldb`; `deskops`; el CapabilityDoc de la capacidad 5 debe existir.
- **Validaciones futuras:** pytest en graph_ui (esperado: 2 passed) y el filtro de `deskops doctor`, cuya salida debe ser solo `capacidad-4`.

## FUTURO

- Un humano decide si la referencia correcta es `88c42d3e` o `8e487eb`.
- Un humano decide qué hacer si la prueba falla. El paso 0 manda detenerse, pero reabrir graph_ui es decisión humana.
- Un nodo ejecutor crea los dos documentos y corre las validaciones.
- Cerrar la tarea y pasar `status` de `draft` es decisión humana o del ritual.
