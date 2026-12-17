# La frontera entre specIR y deskops

Decisiones de JP del 2026-12-17. Responde las notas de deskops del 2026-12-16 y reemplaza lo que deskops
`docs/reconstruccion/a-specir.md` §3 proponía sobre protoátomos, especialización y eventos de anclas.

## Qué es de cada uno

- **deskops:** el trabajo. Tareas, pills, inbox, recibos. El conocimiento de proceso es un pill; no hay átomos de proceso.
- **specIR:** lo estable. Specs, ADR, arquitectura, estilo, reglas de negocio, y si el sistema los cumple.

## El átomo deja de ser un tipo de specIR

Lo que en deskops era un átomo, acá es un nodo del grafo de conocimiento con su clase propia: una decisión, una
política, una restricción, un objetivo, un concepto. La ontología de specIR dice qué es cada cosa; "átomo" no lo dice.
El átomo 5W1H puede quedar como documento de método, por ejemplo para reducir documentos largos.

Por eso specIR no copia `AtomDoc`, `ProtoAtomDoc` ni `CrossroadDoc`. Entrega una migración en dos partes:
- `migrate.sh`: la parte determinista. Convierte lo que se puede decidir por reglas y lista lo que no.
- `migrate.md`: la guía para un agente, que corrige caso a caso lo que el script dejó pendiente.

Los cinco repos no se tocan hasta que a cada uno le toque migrar. Mientras tanto siguen con los modelos de deskops.

## Cómo pasa algo de "por implementar" a "implementado"

No hay traspaso de pills a protoátomos. El spec se declara antes que el código, y la tarea lo hace realidad:

1. specIR tiene el elemento declarado en estado **por implementar**.
2. deskops ejecuta la tarea, que nombra ese elemento, y al cerrarla avisa a specIR.
3. specIR comprueba que los documentos estén bien y que sus pruebas corran.
4. specIR ancla el elemento al código y lo pasa a **implementado**. Si algo falla, no cambia el estado y dice qué faltó.

Con esto se declara también lo que cambia con el tiempo: una función que hoy está en un lugar y va a migrar a otro, o
dos versiones de la misma interfaz.

No todo se puede anclar. Una arquitectura, un estilo de interfaz o un ADR se verifican de otra manera, y cada clase
declara cuál: una regla sobre el grafo, sus partes ya implementadas, o la aceptación de una persona.

## Cambios en el código

No se piden eventos a sldb. kimun ya compara lo anclado contra un commit. Probado el 2026-12-17 con
`kimun declare anchors --since` sobre una función de Python anclada a su docstring:

| Cambio | Estado del ancla |
|---|---|
| solo el cuerpo | `anchored` |
| el docstring | `mutated` |
| la función se renombra | `missing` |

`missing` no propone a dónde se fue la función. Un elemento implementado cuya ancla está `mutated` o `missing` deja de
contar como verificado. Eso se calcula, no se escribe.

## Tipos y composición

El modelo de un documento de specIR se declara en kimun. Lo que importa es componer: la API, el estilo y los
componentes se declaran una sola vez cada uno, y el documento que cubre una pantalla los compone. Vale para documentos
estables (spec, ADR), no para tareas: cómo una tarea extiende a otra es de deskops.

## Cómo se verifica cada cosa del spec

Cada clase declara **una** forma de comprobar que un elemento suyo está de verdad implementado. Los ejemplos son del blog de prueba del plugin; los marcados con * no están en ese store y son inventados para ilustrar.

### Las cuatro formas

- **Ancla:** un código lo implementa. Se comprueba que el docstring sigue igual que cuando se verificó y que hay una evidencia (una prueba que corrió).
- **Regla:** se cumple si una regla sobre el grafo no encuentra violaciones.
- **Partes:** se cumple cuando se cumplen todos los elementos que lo forman.
- **Persona:** alguien lo aceptó, y queda quién y cuándo.

### Interfaz

| Clase | Forma | Ejemplo |
|---|---|---|
| Control | ancla | el botón Publicar, en `PublishButton` |
| Acción | ancla | `handlePublish` |
| Campo de interfaz | ancla | el título en el formulario* |
| Estado de vista | ancla | la lista vacía* |
| Máquina de estados | ancla | cargar, vacío, listo* |
| Componente | ancla | `Button`* |
| Instancia de componente | ancla | el botón Publicar dentro del detalle* |
| Vista | partes | el detalle del post: sus controles, estados e instancias* |
| Pantalla | partes | Posts: sus vistas* |

### API y backend

| Clase | Forma | Ejemplo |
|---|---|---|
| Operación de API | ancla | `POST /posts/{id}/publish` |
| Campo de API | ancla | `title` en el esquema* |
| Handler | ancla | `PostViewSet.publish` |
| Operación de dominio | ancla | publicar un post |
| Capacidad | partes | "el autor publica su post": su operación y su contrato de aceptación* |
| Contrato de aceptación | ancla | la prueba que lo acredita* |
| Política | ancla | `can_publish` |
| Estado de dominio | ancla | `published`* |
| Entidad | ancla | `Post`* |
| Atributo | ancla | `Post.title`* |
| Tabla | ancla | `posts`, en su migración o modelo |

### Arquitectura y lo que no tiene código propio

| Clase | Forma | Ejemplo |
|---|---|---|
| Pieza | regla | el paquete existe y solo depende de lo permitido* |
| Ambiente | persona | quien lo opera confirma que corre* |
| Arquitectura (nueva) | regla | la interfaz no importa del backend* |
| Estilo (nueva) | partes | las pantallas que lo usan cumplen* |
| ADR (nueva) | persona | JP la aceptó |
| Objetivo de negocio (nueva) | persona | quien lo pidió lo da por cumplido* |

`SpecElement`, `Link`, `Evidence` y `Unknown` no llevan fila: la primera es la clase madre, la segunda es el registro de una relación, y las otras dos sostienen la verificación sin implementarse.

Decidido por JP el 2026-12-17 (`desk/drawer/plans/modelo-coherente/decisiones.md`): la tabla queda tal cual; toda política se verifica con ancla, y una política sin código queda por implementar; la aceptación de una persona vence cuando el texto aceptado cambia; la comprobación la hace el motor SHACL de kimun, y una clase nueva elige su forma sin editar el paquete.
