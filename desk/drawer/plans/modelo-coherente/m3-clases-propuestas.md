# A qué clase va cada tipo de conocimiento (borrador para M3, 2026-12-17)

Sale del inventario de deskops (`deskops:desk/drawer/plans/conocimiento-a-specir/inventario.md`, `b33c3c801`): 261 átomos,
de los que 101 son de proceso y se quedan allá como pills. Es una propuesta: la tabla la acepta JP al redactar las micro de M3.

| Grupo | Cuántos | Propuesta | Cómo se verifica |
|---|---|---|---|
| decisión (6 son ADR) | 13 | clase `Decision`, con su contexto, consecuencias y reemplazos (`dcterms:isReplacedBy`) | persona |
| política | 53 | `Policy` (`odrl:Policy`). Las que reparten responsabilidades entre piezas son arquitectura | ancla; regla si es arquitectura |
| restricción | 10 | una forma SHACL si se puede comprobar; si no, una `Policy` que prohíbe (`odrl:prohibition`) | regla o ancla |
| definición | 21 | `skos:Concept` con su `skos:definition`, en un vocabulario del dominio | persona |
| estándar | 11 | una forma SHACL sobre lo que regula, con `dcterms:conformsTo` si hay norma externa | regla |
| capacidad | 36 | no se muda la que describe un comando: eso lo dice el docstring. Solo queda como `Capability` la que declara algo más arriba que el código | partes |
| otro | 13 | no se muda: es detalle del código o registro de una limpieza | — |
| no sé | 3 | a `migrate.md`, lo resuelve un agente o una persona | — |

- **Materializaciones (398).** Las que apuntan a código pasan a ser el ancla `implemented-by` del elemento; las que apuntan
  a un test, su evidencia. Citan 93 átomos: esos enlaces se conservan, también cuando el átomo se parte o no se muda.
- **Lo que no se muda** queda listado con su motivo. `migrate.sh` no borra nada en el repo de origen.
- **La clasificación de deskops es un juicio por título y respuesta**, y unos 25 átomos podrían ir en el grupo vecino. Por
  eso el script toma el grupo de una lista revisada, no lo deduce.
- **Sin `alternatives` en ningún ADR y con un solo reemplazo parcial:** esos campos existen, pero casi no hay datos que probar.
