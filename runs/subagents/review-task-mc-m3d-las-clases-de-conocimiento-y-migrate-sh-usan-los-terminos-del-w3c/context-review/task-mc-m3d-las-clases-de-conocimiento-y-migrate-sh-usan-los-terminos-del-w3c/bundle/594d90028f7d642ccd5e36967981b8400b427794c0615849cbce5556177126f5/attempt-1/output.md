## REFORMULACION

- **Propósito:** que las clases de conocimiento usen términos del W3C. En kimun-plugin-specir, Term es subclase de skos/Concept y Guideline de odrl/Policy. En specIR, migrate.sh declara el origen con prov/wasDerivedFrom y cada Term va en un esquema skos (specir.onto/Vocabulario).
- **Resultado:** cambios en onto.clj, el test de conocimiento y los manifiestos del plugin; en specIR, migrate.sh, docs/modelo/migrate.md y tests/test_migrate.py. Ensayo de M3b sobre /tmp/m3d-ensayo con 147 mudados, 147 wasDerivedFrom y 21 inScheme, registrado en runs/repro/m3d-ensayo.log.
- **Repo:** dos (kimun-plugin-specir y specir), cada uno en un worktree; primero el plugin.
- **Límites:** no es la mudanza real (M3c), no incluye formas SHACL ni convierte Guideline en duties ODRL.

## AMBIGUEDADES

1. "migrate.sh declara el origen ... con dcterms/source" (Rationale y Goal), pero el script dado dice "Origen en PROV-O" y hace `(prov/wasDerivedFrom ...)` y `(skos/inScheme ...)`. Los pasos 6–7 y "migrate.sh ya no escribe dcterms/source" ya se cumplen en el archivo. Obliga a inventar si el estado base es el anterior o uno parcial.
2. "Basta comprobar ... sin depender de la inferencia" frente a "con kimun declare read o una consulta, ... (o, si kimun no infiere subClassOf, la relación subClassOf está declarada)". No queda claro qué criterio de aceptación rige.
3. "Los casos (a), (b) y (c) ... léelos ahí": test_plugin.py no está en el input, así que no sé qué comprueban.
4. "El nodo es deskops.atoms/<id del átomo>": no se fija si el id lleva "atom-". migrate.sh usa el id sin prefijo.
5. "kimun pkg check --lean da ok" y "runs/repro/m3d-ensayo.log": no dicen en qué directorio ni en qué repo se ejecutan.
6. "son 21": no aclara si los dudosos con primer grupo "definición" entran en ese conteo.
7. "Actualizar su comentario" (Guideline): solo se dan contenidos, no el texto final.

## DRY-RUN

Sin ejecutar nada:

- **Lecturas:** onto.clj, test_plugin.py (casos a–c), refresh_manifests.py y los pkg.edn, migrate.sh, test_migrate.py, docs/modelo/migrate.md, m3-grupos.yaml.
- **Cambios previstos:** plugin: subClassOf Term→Concept, subClassOf Guideline→Policy con comentario nuevo, Vocabulario como ConceptScheme, dos aserciones nuevas en `test_each_knowledge_group_has_its_class`, manifiestos regenerados. specIR: cambiar dcterms/source por wasDerivedFrom + nodo prov/Entity + identifier, inScheme en cada Term, actualizar docs y test.
- **Dependencias:** plugin integrado antes que specIR.
- **Validaciones futuras:** `pytest -k knowledge`, `pytest tests/test_migrate.py`, `kimun pkg check --lean`, y el log del ensayo con los conteos 147/147/21.

## FUTURO

- Squash-merge a main y borrado de worktrees: lo hace el coordinador.
- Confirmar la tabla de grupos (hoy supuesta): decide JP.
- Mudanza real sobre specIR: M3c, otro nodo.
- Formas SHACL por restricción y duties ODRL: decisiones posteriores.
