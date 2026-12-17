# A qué clase va cada tipo de conocimiento (borrador para M3, 2026-12-17)

Sale del inventario de deskops (`deskops:desk/drawer/plans/conocimiento-a-specir/inventario.md`, `b33c3c801`): 261 átomos (259 desde las 17 h, JP retiró dos),
de los que 101 son de proceso y se quedan allá como pills. Es una propuesta: la tabla la acepta JP al redactar las micro de M3.

| Grupo | Cuántos | Propuesta | Cómo se verifica |
|---|---|---|---|
| decisión (6 son ADR) | 13 | clase `Decision`, con su contexto, consecuencias y reemplazos (`dcterms:isReplacedBy`) | persona |
| política | 53 | `Policy` (`odrl:Policy`). Las que reparten responsabilidades entre piezas son arquitectura | ancla; regla si es arquitectura |
| restricción | 10 | una forma SHACL si se puede comprobar; si no, una `Policy` que prohíbe (`odrl:prohibition`) | regla o ancla |
| definición | 21 | `skos:Concept` con su `skos:definition`, en un vocabulario del dominio | persona |
| estándar | 11 | una forma SHACL sobre lo que regula, con `dcterms:conformsTo` si hay norma externa | regla |
| capacidad | 36 | según el código de deskops2, que es el que queda: si el docstring ya la dice, no se muda y se ancla; si la dice a medias, se completa el docstring; si no tiene código, es una `Capability` en estado por implementar, o retirada si ya no se quiere | partes |
| otro | 13 | no se muda: es detalle del código o registro de una limpieza | — |
| no sé | 3 | a `migrate.md`, lo resuelve un agente o una persona | — |

- **Materializaciones (398).** Las que apuntan a código pasan a ser el ancla `implemented-by` del elemento; las que apuntan
  a un test, su evidencia. Citan 93 átomos: esos enlaces se conservan, también cuando el átomo se parte o no se muda.
- **Lo que no se muda** queda listado con su motivo. `migrate.sh` no borra nada en el repo de origen.
- **La clasificación de deskops es un juicio por título y respuesta**, y 26 átomos podrían ir en el grupo vecino. Por
  eso el script toma el grupo de una lista revisada, no lo deduce.
- **Sin `alternatives` en ningún ADR y con un solo reemplazo parcial:** esos campos existen, pero casi no hay datos que probar.
- **Capacidades y código** (`deskops:desk/drawer/plans/conocimiento-a-specir/capacidades-y-codigo.md`, `3644887c6`). De los 49
  de capacidad y otro, contra deskops2: el docstring lo dice en 1, a medias en 18, no lo dice en 1, y 29 no tienen código.
  Esos 29 son lo que deskops2 todavía debe, así que descartarlos perdería el pendiente: cada uno se declara por
  implementar o retirado, y eso lo decide una persona.
- **Cuatro átomos ya no calzan con el código.** Se resuelven antes de mudarlos: o cambia el átomo o cambia el código.
- **26 dudosos** traen su segundo grupo posible; una persona revisa solo esos.
