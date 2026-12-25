## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir defina qué es una entidad de dominio bien formada, incluida su herencia, con formas SHACL.
- **Resultado:** en `onto.clj`, un comentario en `DomainEntity` y tres formas nuevas (`EntitySpecializesAnEntity`, `EntityHasOneParent` con Warning, `AttributeBelongsToOneEntity`). En `tests/test_plugin.py`, un caso que cumple y otro que viola cada forma. Manifiestos regenerados y `kimun pkg check --lean` en ok.
- **Repo:** kimun-plugin-specir (en `kimun-plugins`). Referencias en SLDB_1/specir (`decisiones.md`, README del plan).
- **Límites:** fuera el extractor de Django, el aspecto API y los demás aspectos. `test_spec_verdict_over_an_sldb_store` debe seguir dando lo mismo.

## AMBIGUEDADES

1. «Si kimun las toma igual como foco, se ajusta el target y se reporta»: no dice a qué target ajustar. La aclaración propone `sh/targetSubjectsOf rdfs/subClassOf`, pero no fija si es el camino por defecto. Obliga a elegir el target sin criterio cerrado.
2. «Línea base de test_spec_verdict_over_an_sldb_store: la que ese mismo test ya afirma»: las aserciones actuales no vienen en el input. Obliga a suponer su contenido.
3. «armado como test_each_knowledge_group_has_its_class (_declared_workspace y _shape_findings)» y «Los helpers están en tests/test_plugin.py… y se leen ahí»: las firmas de los helpers no están. Delega en un archivo que no viene en el bundle.
4. «decisiones.md, 2026-12-18» como fuente de la regla W3C: el archivo no está en el bundle. La regla de punning solo se puede tomar como citada.
5. «Done When: … kimun pkg check --lean da ok» frente a «ok es "ok": true en kimun pkg check --lean --format json»: el criterio de éxito tiene dos formulaciones distintas.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** sección de dominio de `onto.clj`; helpers y `test_spec_verdict_over_an_sldb_store` en `tests/test_plugin.py`; `scripts/refresh_manifests.py`; `decisiones.md` y README del plan.
- **Cambios previstos:** comentario en `DomainEntity`; tres `sh/NodeShape` nuevos; `test_domain_and_inheritance_aspect` con fixtures que cumplen (base, post) y violan (mala, doble, atributo sin `of-entity`); regenerar `pkg.edn` desde la raíz del plugin.
- **Dependencias:** binario kimun en `/home/jp/proyectos/kimun/bin/kimun`. Sin dependencia de otros aspectos ni de la API.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "domain_and_inheritance or knowledge or verdict"` con `KIMUN_NO_RESIDENT=1` y `KIMUN_BIN`; `kimun pkg check --lean --format json` con `"ok": true`.

## FUTURO

- Un humano decide si acepta el target alternativo si kimun toma las subclases como foco.
- Un humano decide si la severidad Warning de herencia múltiple se mantiene.
- El ejecutor debe reportar al coordinador cualquier ajuste de target.
- Otros nodos: extractor de Django (herencia de modelos), aspecto API (bloquea Hydra en kimun) y cierre con commit (ritual closeout).
