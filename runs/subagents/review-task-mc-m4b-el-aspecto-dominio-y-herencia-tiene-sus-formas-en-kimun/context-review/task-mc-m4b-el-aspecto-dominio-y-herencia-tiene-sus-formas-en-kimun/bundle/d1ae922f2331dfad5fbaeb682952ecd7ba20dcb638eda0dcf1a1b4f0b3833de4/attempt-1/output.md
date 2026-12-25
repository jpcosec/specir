## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir defina qué es una entidad de dominio bien formada, incluida su herencia, mediante formas SHACL.
- **Resultado:** tres formas nuevas en `onto.clj` (`EntitySpecializesAnEntity`, `EntityHasOneParent`, `AttributeBelongsToOneEntity`) y un test que tiene, para cada forma, un caso que cumple y otro que viola.
- **Repo:** `kimun-plugin-specir`. Archivos: `packages/specir/onto/src/specir/onto.clj`, `tests/test_plugin.py` y los manifiestos.
- **Límites:** fuera el extractor de Django, el aspecto API y los demás aspectos. Va en serie con M4.

## AMBIGUEDADES

1. "Si kimun las toma igual como foco, se ajusta el target y se reporta." No dice a qué target ajustar, así que habría que inventarlo.
2. "armado como test_each_knowledge_group_has_its_class (_declared_workspace y _shape_findings)". Las firmas de esos helpers no se dan, así que habría que inventarlas.
3. "test_spec_verdict_over_an_sldb_store sigue dando lo mismo sobre el blog". No hay línea base de lo que da hoy, así que "lo mismo" no se puede verificar.
4. "Por la regla del W3C (decisiones.md, 2026-12-18)". Ese archivo no está en el input, así que su contenido no se puede comprobar.
5. "y los manifiestos" (Scope) y "scripts/refresh_manifests.py" (paso 3). Los manifiestos no aparecen en la lista de `files`, y no se dice en qué repo está el script.
6. "kimun pkg check --lean da ok". No se define qué salida cuenta como "ok".
7. "Rituals: bind the relevant pills". `pills` y `atoms` están vacíos, así que no hay nada que ligar.

## DRY-RUN

- **Lecturas:** `onto.clj` (sección de dominio), `tests/test_plugin.py`, los manifiestos y el README del plan.
- **Cambios previstos:** un `rdfs/comment` en `DomainEntity`; tres NodeShapes en `onto.clj`; un test nuevo con dos fixtures (cumple y viola) en `test_plugin.py`; regenerar manifiestos.
- **Dependencias:** esperar a que el aspecto API (que va primero en la serie) cierre sus cambios en `onto.clj`, para no pisarse. Los helpers de test deben existir antes.
- **Validaciones futuras:** el pytest indicado con `-k "domain_and_inheritance or knowledge or verdict"`, `kimun pkg check --lean` y el test del veredicto sobre el blog.

## FUTURO

- Un humano decide si el foco sobre subclases de la ontología se ajusta o se mantiene, y a qué target.
- Un humano decide si el orden en serie con el aspecto API se mantiene.
- El ejecutor futuro decide cómo cubrir los helpers y la línea base del veredicto, una vez aclaradas las ambigüedades 1 a 3.
