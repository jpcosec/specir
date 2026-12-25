## REFORMULACION

- **Propósito:** que los términos de specIR usen vocabulario W3C. En kimun-plugin-specir, Term es subclase de skos/Concept y Guideline de odrl/Policy, con un esquema `specir.onto/Vocabulario`. En specIR, migrate.sh declara el origen con prov/wasDerivedFrom y cada Term con skos/inScheme.
- **Resultado:** pasan las dos validaciones, `kimun pkg check --lean` da ok, y el log del ensayo muestra 147 mudados, 147 wasDerivedFrom y 21 inScheme. migrate.sh deja de escribir dcterms/source.
- **Repo:** kimun-plugin-specir (onto.clj, test_plugin.py, manifiestos) primero; specIR (migrate.sh, test_migrate.py, docs/modelo/migrate.md) después, en serie.
- **Límites:** no incluye la mudanza real (M3c), ni duties ODRL, ni formas SHACL.

## AMBIGUEDADES

1. "o, si kimun no infiere subClassOf, la relación subClassOf está declarada" frente a "sin depender de la inferencia". No se sabe si la comprobación de herencia es obligatoria o alternativa.
2. "Los casos (a), (b) y (c) ... léelos ahí". Su contenido no está en el input, así que no puedo saber qué conservar.
3. "El nodo es deskops.atoms/<id del átomo>". No dice si `<id>` lleva el prefijo `atom-`. El script usa `term_id` sin prefijo.
4. `deskops.atoms/<id>` como símbolo kimun. Puede leerse como nombre calificado por namespace sin declarar; no indica dónde declararlo.
5. "con su log en runs/repro/m3d-ensayo.log". No dice en qué repo está `runs/`.
6. "Un Term ... son 21". m3-grupos.yaml no está en el input; el 21 no se puede verificar.
7. "git worktree add en cada repo". No hay rutas ni nombres de rama.
8. La nota "Desviación de la tarea" de docs/modelo/migrate.md deja de aplicar. No dice si se borra.

## DRY-RUN

- **Lecturas previstas:** el TaskDoc; decisiones.md (sección W3C); onto.clj; test_plugin.py (`test_each_knowledge_group_has_its_class`); migrate.sh; test_migrate.py; docs/modelo/migrate.md; m3-grupos.yaml; los átomos de desk/atoms en deskops.
- **Cambios previstos:**
  - Plugin: subClassOf para Term y Guideline, esquema Vocabulario, dos comprobaciones nuevas en test_plugin.py, manifiestos regenerados con refresh_manifests.py.
  - specIR: en migrate.sh, prov/wasDerivedFrom, rdf/type prov/Entity, dcterms/identifier y skos/inScheme; se quita dcterms/source. Nuevas aserciones en test_migrate.py y docs actualizados.
- **Dependencias:** M3a (b8981f4) y M3b (e8a4fac9) como base. El plugin debe estar integrado a main antes del worktree de specIR.
- **Validaciones futuras (sin ejecutar):** `pytest -k knowledge` y `pytest tests/test_migrate.py` en sus repos; `kimun pkg check --lean`; ensayo en /tmp/m3d-ensayo con revisión de conteos 147/147/21 y `declare read` sin errores; búsqueda de `dcterms/source` en migrate.sh sin resultados.

## FUTURO

- Squash-merge a main y borrado de worktrees: lo hace el coordinador.
- Mudanza real sobre specIR: M3c.
- Si las Guideline pasan a odrl/duty: decisión posterior de JP.
- Formas SHACL de cada restricción: otra tarea.
- Confirmar la tabla de grupos, que migrate.sh marca como supuesta: decide JP.
