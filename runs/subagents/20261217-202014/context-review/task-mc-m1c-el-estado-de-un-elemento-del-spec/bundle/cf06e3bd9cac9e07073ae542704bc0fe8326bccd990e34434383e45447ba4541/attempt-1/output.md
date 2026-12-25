REFORMULACION

- Propósito: que un elemento del spec de specIR tenga un estado (por-implementar, implementado, retirado) y que kimun conozca las transiciones admitidas entre ellos.
- Resultado: en kimun-plugin-specir, un test muestra que `kimun next` sobre un elemento por-implementar ofrece `implement`; `--advance` lo deja implementado; un estado fuera del esquema es violación SHACL; un elemento declarado sin estado es advertencia.
- Repo: `../../kimun-plugins/kimun-plugin-specir` (de specIR). Archivos: `packages/specir/onto/src/specir/onto.clj`, `packages/specir/onto/pkg.edn`, `tests/test_plugin.py`. Modelo a copiar: `components/scxml/test/kimun/scxml/item_lifecycle.clj` (repo kimun).
- Límites: no exige transiciones (M1f), anclas (M1e) ni versiones (M1g); no agrega campos a modelos Python de specIR. Dependencia: `task-mc-m0-cerrar-lo-abierto`.

AMBIGUEDADES

1. Cita: "Probado en un proyecto temporal el 2026-12-17". No indica si la prueba fue sobre el mismo commit ni sobre la versión actual de kimun, así que el ejecutor no sabe si el patrón sigue vigente.
2. Cita: "KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun". La ruta es local al usuario; no se sabe si el binario ya está compilado con el validador SHACL.
3. Cita: "Evidencia de cierre: ... (b) commit, citado en references como repo-kimun-plugin-specir:<sha>". El sha aún no existe; el ejecutor no puede rellenarlo antes del commit, y el orden de cierre queda sin definir.
4. Cita: "(c) un MaterializationContractDoc (deskops add materialization)". No se indica quién lo crea ni cuándo, ni si es parte de la tarea o de un nodo posterior.
5. Cita: "tests/test_kimun_plugin_suite.py de specIR". El archivo no aparece en la sección Validation con la misma ruta relativa (aparece como `tests/test_kimun_plugin_suite.py` sin prefijo); no queda claro si está en specIR o en el plugin.
6. Cita: "Los conceptos ... y (rdf/type specir.onto/SpecStatus skos/ConceptScheme)". El paso 4 pide tres transiciones y luego "retire dos veces", lo que da cuatro; el número de transiciones y sus IDs (`T`) no están fijados, obligando a elegir nombres.

DRY-RUN

Lecturas previstas: TaskDoc, pills de tests y de guardrails, `onto.clj`, `pkg.edn`, `test_plugin.py`, `item_lifecycle.clj` del repo kimun.

Cambios previstos (solo en el repo del plugin): añadir `[vocab.scxml :as scxml]` al `:require` de `onto.clj`; añadir `vocab/scxml "1.0.0"` a `pkg.edn`; al final de `onto.clj`, declarar la relación `spec-status`, los tres conceptos con su esquema, la máquina `SpecLifecycle`, cuatro transiciones y las formas `SpecStatusIsKnown` y `DeclaredElementHasAStatus` (con `IsNotDeclared` y `HasAStatus`). Luego `refresh_manifests.py` y un test nuevo en `test_plugin.py` que use `_declared_workspace` y `_shape_findings`.

Dependencias: `task-mc-m0-cerrar-lo-abierto` debe estar cerrada; el modelo de kimun debe ser el binario del proyecto, no el de `~/.local/bin`.

Validaciones futuras (no ejecutadas):
- `KIMUN_BIN=... python -m pytest -q tests/test_plugin.py`
- `KIMUN_NO_RESIDENT=1 kimun pkg check --lean`
- `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`

FUTURO

- Un nodo posterior (M1f) define qué exige cada transición.
- Un humano decide cuándo se crea el MaterializationContractDoc y registra el sha del commit en `references`.
- Un humano decide si la suite de specIR se corre solo al cierre de fase, según la pill de pruebas por nivel.
