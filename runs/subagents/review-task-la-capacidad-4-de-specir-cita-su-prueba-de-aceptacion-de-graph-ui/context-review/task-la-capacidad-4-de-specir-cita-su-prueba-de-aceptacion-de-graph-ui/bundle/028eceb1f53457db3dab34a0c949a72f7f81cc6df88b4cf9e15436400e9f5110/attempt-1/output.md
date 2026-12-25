## REFORMULACION

- **Propósito:** que specIR cite la prueba de aceptación de graph_ui para la capacidad de anotar un diagrama o un nodo, para que `deskops doctor` deje de marcarla.
- **Resultado:** una materialización en `specir/capabilities` y un RelationDoc `accepted_by` en `specir/edges`, creados con `sldb docs create`. Después, ninguna capacidad marcada por la regla de prueba de aceptación.
- **Repo:** specir (escritura). graph_ui (solo ejecutar su prueba).
- **Límites:** no tocar la prueba de graph_ui ni la capacidad 5 (según Scope). Si la prueba falla, detenerse y reportarlo. Pills y átomos ligados: ninguno (`pills: []`, `atoms: []`).

## AMBIGUEDADES

1. Identidad de la capacidad. El título y los archivos dicen "La capacidad 4" y "materialization-capacidad-4". Pero Rationale dice "graph_ui escribió la prueba de la capacidad 5, anotar un diagrama o un nodo", y Goal dice "deja de marcar la capacidad 5". Para ejecutar habría que inventar si es la 4 o la 5, y qué prueba citar.
2. Criterio de salida de doctor. Done When dice "la segunda validación no lista ninguna capacidad", pero el input no muestra qué imprime `deskops doctor` cuando no hay marcas. Para verificarlo habría que inventar el formato de salida esperado.
3. Comando de creación. Se indica `sldb docs create --store .sldb` con `SLDB_NO_RESIDENT=1`, sin flags de cuerpo, sin ruta base de `.sldb` ni formato de entrada. Habría que inventar cómo se crean los documentos.
4. Campos del modelo. Implementation Path dice que los archivos de la capacidad 1 "son el modelo, campo por campo", pero esos archivos no están en el input. Habría que inferir el cuerpo y las claves del frontmatter.
5. Atributo de verificación. El RelationDoc se crea con `"verificacion": "sin_verificar"`, y Done When exige que la prueba pase. No se dice si ese valor cambia tras el paso. Habría que inventar el estado final.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** el TaskDoc; `ritual-execution` (solo la tarea activa), `ritual-testing` (validación mínima primero) y `ritual-closeout` (validar antes del commit); los modelos de la capacidad 1, que no vienen en el input.
- **Cambios previstos:** crear `specir/capabilities/materialization-capacidad-4-anotar-un-diagrama-o-un-nodo.md` y `specir/edges/capacidad-4-anotar-un-diagrama-o-un-nodo-accepted-by.md` con `sldb docs create`.
- **Dependencias:** graph_ui con pytest, `sldb` y `deskops` disponibles, y la prueba pasando (paso 0).
- **Validaciones futuras:** `pytest -q tests/e2e_acceptance_annotate.py` en graph_ui, y el grep de doctor sobre specir. El resultado conjunto debe dejar cero capacidades marcadas.

## FUTURO

- Un humano decide el número correcto de la capacidad (4 o 5), según la ambigüedad 1.
- Un humano decide el valor final de `verificacion` tras pasar la prueba (ambigüedad 5).
- El closeout, con `ritual-closeout`, confirma la validación, actualiza el tablero y prepara el commit.
- Un nodo posterior vincula átomos si el closeout lo exige, ya que `atoms` está vacío.
