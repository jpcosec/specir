## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir defina qué es una entidad de dominio bien formada, incluida su herencia (`rdfs:subClassOf` entre elementos `DomainEntity`), con formas SHACL.
- **Resultado:** en `onto.clj`, un comentario en `DomainEntity` y tres formas: `EntitySpecializesAnEntity`, `EntityHasOneParent` (Warning) y `AttributeBelongsToOneEntity`. En `tests/test_plugin.py`, `test_domain_and_inheritance_aspect` con un caso que cumple y otro que viola cada forma. Manifiestos regenerados, con `kimun pkg check --lean` en ok.
- **Repo:** kimun-plugin-specir (`/home/jp/proyectos/kimun-plugins/kimun-plugin-specir`).
- **Límites:** fuera el extractor de Django, el aspecto API y los demás aspectos.

## AMBIGUEDADES

1. "Línea base de test_spec_verdict_over_an_sldb_store: la que ese mismo test ya afirma (un solo shapes/Warning sobre el control, y las dos violaciones del caso roto)." El input no trae esas aserciones. Habría que inventar el resultado esperado sobre el blog.
2. "armado como test_each_knowledge_group_has_its_class (_declared_workspace y _shape_findings)". Ni el test de referencia ni los helpers aparecen en el input. Habría que inferir su firma y la forma de sus fixtures.
3. "entity-otra" aparece solo como padre de entity-doble. No se dice si debe declararse `DomainEntity`, ni si necesita atributo o `persisted-in`. Sin eso no se sabe si aparecen hallazgos extra.
4. "Las subclases de la ontología, como DomainEntity subClassOf SpecElement, son clases y no instancias de DomainEntity". El input no contiene `onto.clj`, así que esta afirmación no se puede verificar desde el encargo.
5. "-k "domain_and_inheritance or knowledge or verdict"". No dice si basta con que pase el test nuevo o si todos los tests seleccionados deben pasar.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** `onto.clj` (sección de dominio), `tests/test_plugin.py` (helpers y test de referencia), `decisiones.md` y el README del plan, `scripts/refresh_manifests.py`.
- **Cambios previstos:** un `rdfs/comment` en `DomainEntity`; tres `sh/NodeShape`; la función `test_domain_and_inheritance_aspect` con casos que cumplen (entity-base, entity-post) y que violan (entity-mala, entity-doble, entity-otra, atributo sin `of-entity`); regenerar `pkg.edn`.
- **Dependencias:** binario kimun en `KIMUN_BIN`, Python y pytest. `AttributeBelongsToOneEntity` depende de `of-entity`.
- **Validaciones futuras:** el pytest indicado, con `test_spec_verdict_over_an_sldb_store` sin cambio de resultado; `kimun pkg check --lean --format json` con `"ok": true`.

## FUTURO

- Si kimun toma las clases de la ontología como foco, la decisión de ajustar el target y el reporte al coordinador los toma el ejecutor con la evidencia de la ejecución.
- La línea base real de `test_spec_verdict_over_an_sldb_store` la debe leer el ejecutor del test; si no coincide con lo esperado, lo decide un humano.
- Que el extractor de Django lea la herencia de los modelos corresponde a otra micro.
- El orden en serie de M4 frente al aspecto API (que espera a Hydra en kimun) lo decide el coordinador.
