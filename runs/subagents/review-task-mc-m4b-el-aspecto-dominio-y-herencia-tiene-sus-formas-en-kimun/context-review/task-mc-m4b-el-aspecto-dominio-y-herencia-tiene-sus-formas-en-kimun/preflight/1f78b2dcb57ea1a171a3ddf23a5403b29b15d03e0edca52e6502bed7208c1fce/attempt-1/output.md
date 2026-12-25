## REFORMULACION

- **Propósito:** Que la ontología de dominio y herencia de `kimun-plugin-specir` defina qué es una entidad de dominio bien formada, con formas SHACL para la herencia y la pertenencia de atributos.
- **Resultado:** Tres formas nuevas en `onto.clj` (`EntitySpecializesAnEntity`, `EntityHasOneParent`, `AttributeBelongsToOneEntity`) y un test `test_domain_and_inheritance_aspect` con un caso que cumple y otro que viola cada forma.
- **Repo:** `kimun-plugin-specir`. Se tocan `onto.clj`, `tests/test_plugin.py` y los manifiestos.
- **Límites:** No incluye el extractor de Django, el aspecto API ni los demás aspectos. No depende de otras tareas (`depends_on: []`).

## AMBIGUEDADES

1. **Foco de `EntityHasOneParent`.** Dice: "(sh/NodeShape specir.onto/EntityHasOneParent): path rdfs/subClassOf, sh/maxCount 1, severidad Warning", sin targetClass. Sin él no se sabe qué nodos se validan, y habría que inventarlo.
2. **Caso "entity-mala" sin tipo.** Dice: "(rdfs/subClassOf entity-mala specir.onto/Handler), que da Violation de EntitySpecializesAnEntity". No consta que `entity-mala` sea `DomainEntity`. Si no lo es, la forma no se dispara; habría que inventar su tipo.
3. **Padres de `entity-doble`.** Dice: "entity-doble con dos padres", sin nombrar a los padres. Habría que inventarlos.
4. **Fallback de kimun.** Dice: "Si kimun las toma igual como foco, se ajusta el target y se reporta". No se sabe a qué target ni a quién reportar.
5. **"Lo mismo" en el blog.** Dice: "test_spec_verdict_over_an_sldb_store sigue dando lo mismo sobre el blog". No hay una salida base de referencia, así que no se puede comparar.
6. **Manifiestos.** Dice: "Fuera… los manifiestos" en Scope, pero en Implementation Path aparece "scripts/refresh_manifests.py" sin decir qué archivos cambian ni desde qué directorio correr el script.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** la sección de dominio de `onto.clj` (junto a `EntityIsPersisted` y `EntityHasAttributes`), `tests/test_plugin.py` (helpers `_declared_workspace` y `_shape_findings`) y `scripts/refresh_manifests.py`.
- **Cambios previstos:** un `rdfs/comment` en `DomainEntity`, tres `sh/NodeShape` nuevos en `onto.clj`, una función de test con dos fixtures (cumple y viola) y la regeneración de manifiestos.
- **Dependencias:** ninguna declarada. El padre `task-mc-m4-todos-los-aspectos` solo lo referencia.
- **Validaciones futuras:** el `pytest -k "domain_and_inheritance or knowledge or verdict"` indicado y `kimun pkg check --lean`, que debe dar ok.

## FUTURO

- Si kimun toma las subclases de la ontología como foco de `EntitySpecializesAnEntity` (punto 4). Lo decide el comportamiento de kimun, que debe confirmar un humano o un nodo de ejecución.
- La línea base de `test_spec_verdict_over_an_sldb_store` (punto 5), que debe producir quien ejecute la tarea.
- Si la severidad Warning de `EntityHasOneParent` se mantiene. Es una decisión de diseño de JP.
- La micro del extractor de Django que leería la herencia real de los modelos. Es otro nodo.
