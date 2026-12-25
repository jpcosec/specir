## REFORMULACION

- **Propósito:** alinear las clases de conocimiento y `migrate.sh` con los términos del W3C (skos, prov, odrl). Esto corrige los atajos de M3a y M3b: `closeMatch` en lugar de `subClassOf`, y `dcterms/source` en lugar de `prov/wasDerivedFrom`.
- **Resultado:** en `onto.clj`, Term es `subClassOf skos/Concept` y Guideline es `subClassOf odrl/Policy`, con un esquema `skos/ConceptScheme`. En `migrate.sh`, cada átomo se declara con `prov/wasDerivedFrom` hacia un `prov/Entity`, y cada Term con `skos/inScheme`. Se actualizan tests, docs y el log del ensayo (147 mudados, 147 wasDerivedFrom, 21 inScheme).
- **Repos:** `kimun-plugin-specir` primero, luego `specIR`, en worktrees serializados. La integración la hace el coordinador.
- **Límites:** no incluye la mudanza real (M3c), ni formas SHACL, ni convertir Guidelines en duties ODRL.

## AMBIGUEDADES

1. Paso 4: "o, si kimun no infiere subClassOf, la relación subClassOf está declarada". La aclaración dice: "sin depender de la inferencia". No queda claro qué aserción debe comprobar el test. Obliga a elegir entre ambas.
2. Paso 2: "Actualizar su comentario: es una política ODRL sobre cómo se construye el sistema". No se da el texto exacto del `rdfs/comment` de Guideline. Obliga a redactarlo.
3. Paso 6: "El nodo es deskops.atoms/<id del átomo>". No se define el formato del id. Obliga a inventar un esquema de identificadores.
4. "Un Term es un átomo del grupo definición en m3-grupos.yaml; son 21." El YAML no está en el input. No se puede verificar el conteo de 21 ni qué átomos son.
5. Frontmatter: `repo-kimun-plugin-specir:4508643` frente a "(b8981f4)" en Rationale y Aclaraciones. No queda claro desde qué commit base crear el worktree. Obliga a elegir.
6. "Los casos (a), (b) y (c) ... léelos ahí". Su contenido no está en el input. Obliga a suponerlos para escribir las comprobaciones del test.
7. "kimun.lock.edn apuntando al paquete onto": no se indica la ruta ni la versión. Obliga a inventar la configuración del proyecto de ensayo.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** `onto.clj`, `test_plugin.py` (casos a/b/c, test_each_knowledge_group_has_its_class), `refresh_manifests.py`, `migrate.sh`, `test_migrate.py`, `docs/modelo/migrate.md`, `m3-grupos.yaml`.
- **Cambios previstos:**
  - `onto.clj`: reemplazar closeMatch por subClassOf; añadir Guideline→odrl/Policy; declarar el esquema.
  - `test_plugin.py`: añadir dos comprobaciones de jerarquía.
  - Regenerar los `pkg.edn`.
  - `migrate.sh`: cambiar dcterms/source por wasDerivedFrom y nodo `prov/Entity`; añadir inScheme a los Terms.
  - Actualizar `migrate.md` y `test_migrate.py`.
- **Dependencias:** specIR depende de que el plugin esté integrado en main.
- **Validaciones futuras:** los dos pytest de la sección Validation; `kimun pkg check --lean`; ensayo en `/tmp/m3d-ensayo` con su log en `runs/repro/m3d-ensayo.log`.

## FUTURO

- El coordinador hace squash-merge a main de cada repo y borra los worktrees.
- Un humano decide si el conteo de 21 Terms del YAML es correcto.
- Un humano decide el base commit (4508643 o b8981f4) si la ambigüedad 5 no se resuelve.
- La mudanza real queda para M3c, y la forma SHACL de cada restricción queda para otra tarea.
