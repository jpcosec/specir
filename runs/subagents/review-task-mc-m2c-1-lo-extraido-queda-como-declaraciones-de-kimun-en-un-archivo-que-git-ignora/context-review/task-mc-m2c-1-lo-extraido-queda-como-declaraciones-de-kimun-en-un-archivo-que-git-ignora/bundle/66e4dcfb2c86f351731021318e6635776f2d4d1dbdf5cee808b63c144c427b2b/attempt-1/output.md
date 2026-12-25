**REFORMULACION**

- **Propósito:** que lo que extraen los extractores de specIR (documentos de sldb en `specir/extracted` y `specir/anchors`) viva en kimun como declaraciones sin versionar (M2).
- **Resultado:** un subcomando `specir extract kimun --store --project [--commit]` que regenera `<project>/kimun/specir/extraido.clj` (ns `specir.extraido`) con las proposiciones que leen los readers, más una pasada `prov/Activity` y `prov/wasGeneratedBy` por sujeto. Añade esa ruta a `.gitignore`, es idempotente y no cambia el veredicto de shapes.
- **Repo:** `specir`.
- **Límites:** no cambia los extractores ni `write.py`, no toca `specir impact` (M2c-2) ni `scripts/migrate.sh`.

**AMBIGUEDADES**

1. "las rutas se toman del lock del proyecto si las tiene; si no, de KIMUN_PLUGIN_SPECIR o <SPECIR_WORKSPACE>/../../…": `SPECIR_WORKSPACE` no está definido y no se dice el formato del lock. Obligaría a inventar la resolución de `specir/onto` y `specir/readers`.
2. "Si ya existe, lo vacía primero… Si kimun no ofrece vaciarlo, se borra el archivo": no se nombra el comando de kimun que vacía un archivo. Obligaría a inventar la CLI de kimun.
3. "Las que no se pueden escribir como forma van al Report como pendientes": no hay criterio de "no escribible". Obligaría a inventar la lista de tipos soportados.
4. "con los prefijos que usan las formas": no se da el mapa de prefijos (rdf, prov, dcterms) ni su fuente.
5. "sha el commit del árbol extraído (commit= o git rev-parse HEAD del store)": no se dice qué pasa si el store no está bajo git.
6. "repo el nombre de su carpeta": no se indica qué carpeta (la del store, la raíz del proyecto o la del repo fuente).
7. "en lotes (do …) … o en un solo (do …) si kimun lo acepta": la elección queda sin criterio previo.
8. "hallazgos_shapes en migrate.sh": `migrate.sh` no está en el input, así que no se sabe cómo se compara código, doc y forma.
9. "kimun-plugin-specir/tests/fixtures/blog-store": la ruta es de otro repo y no se indica dónde buscarla.
10. `SLDB_NO_RESIDENT`, `KIMUN_NO_RESIDENT` y `PYTHONHASHSEED`: su efecto no se define.

**DRY-RUN** (hipotético, sin ejecutar)

- **Lecturas:** el TaskDoc; `migrate.sh` (`main_spec`) y `tests/test_migrate.py` como referencia; `src/specir/cli.py` (grupo `extract_group`); el paquete `specir.extract`; el store del blog.
- **Cambios previstos:** crear `to_kimun.py` con `declare_extracted`; añadir el subcomando al grupo `extract`; crear `docs/modelo/extraido-en-kimun.md` y `tests/extract/test_to_kimun.py`.
- **Ejecución hipotética:** copiar el store a `tmp_path`; crear un proyecto git temporal con el lock; leer con `kimun declare read --format json`; convertir a formas; regenerar `extraido.clj`; declarar por lotes; añadir la pasada PROV; actualizar `.gitignore`.
- **Dependencias:** binario `kimun`, plugin specir con `onto` y `readers`, git, fixture `blog-store`, pytest.
- **Validaciones futuras:** el pytest indicado; `git status` sin `extraido.clj`; `declare read` lo carga; `wasGeneratedBy` por sujeto; `kimun doctor` igual antes y después; segunda corrida idéntica.

**FUTURO**

- Decidir si el skip de pytest sin kimun cumple el guardrail, que exige detenerse y reportar el bloqueo y no saltar en silencio.
- Elegir entre lotes y `(do …)` único según la medición que haga el ejecutor.
- Confirmar la ubicación del fixture `blog-store` para este repo.
- Validar con el dueño del `onto` el criterio de "no escribible".
- Decidir cuándo M2c-2 reemplaza la lectura del store en `specir impact`.
