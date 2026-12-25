## REFORMULACION

- **Propósito:** alinear las clases de conocimiento y la migración de specIR con los términos del W3C, según la decisión de JP del 2026-12-18.
- **Resultado:** en `kimun-plugin-specir`, `Term` pasa a subclase de `skos/Concept` y `Guideline` a subclase de `odrl/Policy`, con un esquema `specir.onto/Vocabulario`. En specIR, `migrate.sh` emite `prov/wasDerivedFrom` hacia un nodo `prov/Entity` y `skos/inScheme` en cada Term, y deja de escribir `dcterms/source`. El ensayo debe dar 147 mudados, 147 `wasDerivedFrom` y 21 `inScheme`.
- **Repo:** dos repos en serie: primero `kimun-plugin-specir` (onto.clj, tests/test_plugin.py, manifiestos), luego specIR (migrate.sh, docs/modelo/migrate.md, tests/test_migrate.py).
- **Límites:** fuera la mudanza real (M3c) y las formas SHACL de cada restricción concreta.

## AMBIGUEDADES

1. "Declarar el esquema ... con su rdfs/comment": no se da el texto del comentario. Habría que inventarlo.
2. "Los casos (a), (b) y (c) siguen igual": esos casos no aparecen en el input. No se puede saber qué comprueban.
3. "o, si kimun no infiere subClassOf, la relación subClassOf está declarada": la disyunción no dice qué aserción cuenta como cumplida. Habría que elegir un criterio.
4. "con kimun declare read o una consulta": no se especifica qué consulta. Habría que inventarla.
5. "Repetir el ensayo como en M3b": el procedimiento de M3b no está en el input. Habría que reconstruir cómo se prepara `/tmp/m3d-ensayo`.
6. "Dos worktrees, uno por repo, en serie" y "después de integrar el plugin": no se dice cómo se crean los worktrees ni qué significa "integrar". Habría que decidirlo.
7. "los manifiestos": no se listan cuáles son. Habría que inferirlos.
8. "A cada Term agregarle skos/inScheme": no hay regla para saber qué átomos son Term. El número 21 queda sin criterio de selección.
9. "lo que exige va como odrl/duty": no se dice si las Guideline existentes deben convertirse. Habría que decidirlo.

## DRY-RUN

Simulación sin ejecutar nada:

- **Lecturas:** onto.clj, test_plugin.py y los manifiestos del plugin; migrate.sh, docs/modelo/migrate.md y test_migrate.py de specIR; la decisión en `decisiones.md`.
- **Cambios previstos:** en onto.clj, sustituir `closeMatch` por `subClassOf`, añadir `Guideline ⊑ odrl/Policy`, declarar el esquema. En test_plugin.py, añadir dos comprobaciones en `test_each_knowledge_group_has_its_class`. En migrate.sh, cambiar `dcterms/source` por `prov/wasDerivedFrom` y `rdf/type prov/Entity`, y añadir `skos/inScheme`. Actualizar docs y tests.
- **Dependencias:** el plugin debe quedar integrado antes de tocar specIR. `refresh_manifests.py` debe correr antes de `kimun pkg check --lean`.
- **Validaciones futuras:** los dos `pytest` del campo Validation, `kimun pkg check --lean` en ok, y el log `runs/repro/m3d-ensayo.log` con los conteos esperados.

## FUTURO

- Texto del `rdfs/comment` del esquema: lo decide JP.
- Si las Guideline existentes deben reescribirse con `odrl/duty` o `odrl/prohibition`: lo decide JP o un nodo de contenido.
- Si `kimun declare read` infiere `subClassOf`: lo establece el ejecutor al correr la validación.
- Mudanza real (M3c) y formas SHACL: otros nodos.
