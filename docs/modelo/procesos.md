# Procesos: el activity desde aristas y los ids BPMN

El aspecto procesos se dibuja como un spec `activity`. `specir.visual.activity_from_edges` lo genera desde las
aristas de un grafo (un paso por nodo, una rama por arista, la etiqueta `relation_type [condición]`, las
aristas terminales como pasos finales; se robó de `deskops/operations/flujo.py`, 2026-12-16) y
`render_to_file` acepta ese dict directamente. Con un dict, la salida se llama `<id>.<ext>` y la cabecera de
trazabilidad dice `spec en memoria <id>`; el YAML temporal lo escribe `render_to_file` en su propio directorio,
no el consumidor.

## Ids de los elementos BPMN

El renderer `bpmn` da a cada paso un id estable, formado con el `id` del paso (`<paso>`, el nombre del nodo:
el documento de su dirección de sldb (`st/Modelo/nombre` o la vieja `Modelo:nombre`); si no es una dirección, lo que va después del último `/`):

| Elemento | Id |
|---|---|
| Paso de `kind` `decision` o `merge` (compuerta) | `Gateway_<paso>` |
| Cualquier otro paso, con o sin `branches` (tarea) | `Task_<paso>` |
| Paso de evento intermedio | `Event_<paso>` |
| Inicio (`data.start`) | `StartEvent_<start>` |
| Fin (`data.end`) | `EndEvent_<end>` |

Tener `branches` no vuelve compuerta a un paso: `activity_from_edges` no pone `kind`, así que todos salen como `Task_`.

`<paso>` pasa por `_ncname`: los caracteres fuera de `[A-Za-z0-9_.-]` se vuelven `_`, y se antepone `_` si el
primero no es letra ni `_` (el paso `a b` da `Task_a_b`). Solo un choque agrega sufijo: el segundo id igual
queda `..._2`, el tercero `..._3`. Renderizar dos veces el mismo spec da los mismos ids.
