## REFORMULACION

- **Propósito:** que las capacidades 1 a 6 de specIR citen la prueba que las acredita (`accepted_by` hacia un `MaterializationContractDoc`), para cumplir la regla `rule-specir-capability-has-an-acceptance-test`.
- **Resultado:** para la capacidad 6, una materialización y un `RelationDoc` que citan `graph_ui:tests/e2e_notation_export.py`, con esa prueba en verde. Para las capacidades 1 a 5, una nota a graph_ui pidiendo una prueba por capacidad. `deskops doctor` sigue listando 1 a 5.
- **Repo:** specIR en `/home/jp/proyectos/SLDB_1/specir`, con el store `.sldb`. La prueba vive en `UIs/graph_ui`.
- **Límites:** no se escriben pruebas de graph_ui, no se retiran las capacidades 1 a 5 y no se verifica el `RelationDoc` (`verificacion: sin_verificar`). Si la prueba de la 6 no pasa, la tarea se detiene.

## AMBIGUEDADES

1. "Si la prueba no pasa, la tarea se detiene en su informe de cierre": no define qué es el informe de cierre ni dónde se escribe. Obliga a inventar formato y destino.
2. "deskops doctor sigue mostrando esas cinco, y eso es lo esperado, no un fallo": no dice si doctor debe salir con código 0 o si la tarea cierra con doctor en error. Obliga a elegir el criterio de aprobación.
3. "grep -o \"rule-specir-capability-has-an-acceptance-test[^}]*capacidad-[0-9]\"": asume un formato de salida de `deskops doctor` con delimitador `}` que el input no documenta. Obliga a suponer cómo luce la salida.
4. "Revisado el 2026-12-17 contra UIs/graph_ui/tests... Solo la capacidad 6 tiene una prueba que hace lo que dice": el input no dice cómo se verificó. Obliga a aceptar la afirmación o a recorrer los tests por cuenta propia.
5. "Ver cualquiera de los 8 tipos de diagrama del store": el número 8 no tiene fuente en el input. Obliga a asumirlo para redactar la nota.
6. "status: draft" con "current_node: ritual-execution" e "history: []": no queda claro si la tarea está autorizada a ejecutarse en estado draft.

## DRY-RUN

- **Lecturas previstas:** el TaskDoc; `specir/capabilities/materialization-capacidad-6-...md`; `specir/edges/capacidad-6-...-accepted-by.md`; `materialization-capacidad-7-...md` como modelo; el docstring de `UIs/graph_ui/tests/e2e_notation_export.py`; los rituales execution, testing y closeout.
- **Cambios previstos, en orden:**
  1. Correr `pytest -q tests/e2e_notation_export.py` en graph_ui. Si falla, detener.
  2. Crear la materialización con `sldb docs create --store .sldb`, con los campos listados.
  3. Crear el `RelationDoc` `accepted_by` con `origen: declarado` y `verificacion: sin_verificar`.
  4. Enviar la nota a graph_ui con `deskops message send --to graph_ui --kind suggestion`, con los cinco títulos.
  5. Correr `deskops doctor --root .` y aplicar el grep.
- **Dependencias:** Python con pytest en graph_ui; CLIs `sldb` y `deskops`; el store `.sldb`.
- **Validaciones futuras:** pytest en verde; la salida de doctor no lista capacidad-6 y sí lista 1 a 5; la nota figura en el inbox de graph_ui; el `RelationDoc` queda con `sin_verificar`.

## FUTURO

- Un nodo o persona de graph_ui escribe las pruebas de aceptación de las capacidades 1 a 5.
- Un humano decide si la tarea cierra con `deskops doctor` todavía en error.
- M1 en kimun verifica el `RelationDoc`.
