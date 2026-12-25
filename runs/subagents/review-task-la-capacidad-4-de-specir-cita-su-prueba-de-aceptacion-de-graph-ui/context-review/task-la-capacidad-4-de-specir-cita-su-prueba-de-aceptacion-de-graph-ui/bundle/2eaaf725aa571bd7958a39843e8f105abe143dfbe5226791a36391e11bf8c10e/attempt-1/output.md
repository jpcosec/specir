## REFORMULACION

- **Propósito:** que specIR cite la prueba de aceptación de la capacidad 4 (anotar un diagrama o un nodo) mediante `graph_ui:tests/e2e_acceptance_annotate.py`.
- **Resultado:** una materialización en `specir/capabilities` y un RelationDoc `accepted_by` en `specir/edges`. `deskops doctor` deja de marcar la capacidad 4 y la segunda validación no imprime nada.
- **Repo:** `specir` (`/home/jp/proyectos/SLDB_1/specir`). La prueba vive en `UIs/graph_ui`.
- **Límites:** no tocar la prueba de graph_ui ni la capacidad 5. Si la prueba falla, detenerse y reportarlo.

## AMBIGUEDADES

1. "Igual que la capacidad 1 ... son el modelo, campo por campo." Los archivos de la capacidad 1 no están en el input. Cuerpo, tags y formato exacto de los documentos quedarían por inventar.
2. "creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1" frente a "Materialización specir/...md". No se dice si los archivos se crean con el CLI o a mano, ni si existe `.sldb`.
3. "attributes como JSON {"origen": "declarado", ...}". No se indica si va como objeto YAML en el front matter o como cadena JSON.
4. "python -m pytest -q tests/e2e_acceptance_annotate.py". No se especifica el entorno Python, y el contenido del test no está en el input, así que no se sabe qué comprueba. Tampoco el formato de salida de `deskops doctor` que espera el grep.
5. "references: [..., 88c42d3e]", "atoms: []", "pills: []". El input no resuelve `88c42d3e` ni liga átomos o pills. El ritual de ejecución pide "bind the relevant pills" y no hay ninguna que enlazar.
6. "task_type: task.code" frente a un encargo que solo escribe documentos. No está claro si se espera cambio de código.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** el TaskDoc; `ritual-execution` como ritual activo; los archivos de la capacidad 1 como modelo; `tests/e2e_acceptance_annotate.py` de graph_ui.
- **Cambios previstos:** crear `specir/capabilities/materialization-capacidad-4-anotar-un-diagrama-o-un-nodo.md` con `target_kind: test` y `target_identity: graph_ui:tests/e2e_acceptance_annotate.py`. Crear `specir/edges/capacidad-4-anotar-un-diagrama-o-un-nodo-accepted-by.md` con `relation_type: accepted_by`. Nada más.
- **Dependencias:** la prueba de graph_ui pasa (según el TaskDoc, 1 passed el 2026-12-18). `sldb` y `deskops` disponibles.
- **Validaciones futuras:** el pytest de graph_ui y el `deskops doctor` con el grep indicado, que no debe imprimir nada.

## FUTURO

- Un humano decide si una prueba fallida bloquea el cierre o reabre la tarea.
- Commit y paso del board a cerrado: los decide el ritual de cierre o un humano.
- Un nodo de cierre decide si enlazar átomos durables.
- Si la capacidad 1 usada como modelo no coincide con lo que espera el TaskDoc, lo decide un humano.
