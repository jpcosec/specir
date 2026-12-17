# Qué guarda el grafo de lo que se extrae del código (borrador para M2a, 2026-12-17)

JP decidió que lo copiado del código se recalcula y no se versiona (`decisiones.md`, "El spec y el código"). En el grafo de
kimun queda solo lo que no se puede leer por el ancla, o lo que hace falta para unir capas sin abrir el código. Todo lo
demás se lee del código cuando se pide.

## Lo que guarda todo elemento extraído

- **Identidad:** su término en kimun y su clase.
- **`origen` derivado:** quién lo sacó, con qué regla y en qué commit, como hoy.
- **El ancla `implemented-by`:** `(at "ruta" {:docstring "Clase.metodo"})`. Reemplaza a `symbol`.
- **Sus relaciones con otras capas** (`triggers`, `handled-by`, `executes`, `persisted-in`…). Son lo que usa impacto.

## Lo que guarda además cada clase

Columnas: lo que hoy escribe el extractor, lo que se queda y lo que se lee por el ancla.

| Clase | Hoy | Se queda | Se lee por el ancla |
|---|---|---|---|
| Operación de API | title, description, method, route, symbol, desconocidos | `method` y `route`: unen la llamada del frontend con el handler sin abrir el código | title, description; `symbol` pasa a ser el ancla; los desconocidos pasan a ser `Unknown` (M1d) |
| Handler | title, description, framework, symbol | nada más | el resto |
| Operación de dominio | title, description, symbol | nada más | el resto |
| Campo de API | title, description, serializer | nada más | el resto |
| Control | title, description, component, kind | `test_id` y `accessible_name` cuando existen: los usa el chequeo con Playwright | title, description, component, kind |
| Acción | title, description, event | nada más | el resto |
| Política | title, description, statement | nada más | `statement` es el código de la condición |
| Pieza | title, description | nada más | el resto |
| Pantalla, entidad, atributo, tabla, estado | lo que escriben hoy | nada más | el resto |

`RelationDoc.sitios` (dónde aparece cada relación en el código) deja de guardarse: cada extremo tiene su ancla.

## Dónde vive lo extraído

En una carpeta de kimun que git ignora, y se regenera con una pasada de los extractores. Cada archivo de código se lee
una sola vez por pasada. Lo que una persona declara sobre un elemento extraído (estado, evidencia, aceptación) va en el
spec versionado y apunta al término. Por eso el término tiene que ser estable entre pasadas: es la clase más el ancla.

## Lo que falta decidir

:::question
¿La tabla de lo esencial queda así?

Decide qué se sigue guardando en el grafo de lo extraído del código. Todo lo demás se lee del código cuando se pide, y ya no se guarda ni se versiona.

- [ ] Sí, tal cual
- [ ] Sí, con los cambios que anoté en las filas

Recommended: Sí, tal cual
:::

:::question
¿Los títulos se guardan?

Sin título, una vista o un diagrama tiene que abrir el código para mostrar un nombre legible de cada nodo. Con título, se guarda una copia que puede quedar vieja.

- [ ] No — el nombre se lee por el ancla al dibujar
- [ ] Sí — el título se guarda y se recalcula en cada pasada, igual que el resto de lo extraído

Recommended: Sí — el título se guarda y se recalcula en cada pasada, igual que el resto de lo extraído
:::
