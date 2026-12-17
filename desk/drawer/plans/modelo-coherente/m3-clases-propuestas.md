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
- **Capacidades y código** (`deskops:desk/drawer/plans/conocimiento-a-specir/capacidades-y-codigo.md`, `4537e4247`, ya con
  los docstrings de deskops2 completados). De las 36 capacidades, contra deskops2: el docstring la dice en 9, a medias en
  9, no la dice en 1, y 17 no tienen código. Las 9 primeras se anclan. En las otras 27 falta todo o parte: cada una se
  declara por implementar o retirada, y eso lo decide una persona. Dos ya están resueltas: la de `sldb_cache` la retiró JP,
  y `sldb-extraction…` es código de sldb, no de deskops.
- **Los 13 de "otro"**: 12 no tienen código en deskops2 porque describen pruebas, limpiezas o un propósito. No son pendientes.
- **Cuatro átomos que no calzaban con el código** ya los resolvió JP: uno corregido, dos retirados y uno se retira en el corte.
- **26 dudosos** traen su segundo grupo posible; una persona revisa solo esos.
