REFORMULACION
- Propósito: que un elemento del spec solo pueda estar "implementado" si cumple la forma de verificación que declara su clase (task-mc-m1f).
- Resultado: en `onto.clj`, cuatro marcadoras (AnchorVerified, RuleVerified, PartsVerified, PersonVerified), tres relaciones nuevas (has-part, checked-by-rule, accepted-by-person), cuatro formas SHACL con `sh/or` sobre `ElementIsNotImplemented`, una forma `ImplementedElementHasAForm` sobre SpecElement; registro en `pkg.edn` (`:provides :shapes`) y `refresh_manifests.py`; un test nuevo en `tests/test_plugin.py` con casos que cumplen y violan, más una clase inventada `app.specir/Inventada`.
- Repo: kimun-plugin-specir (`../../kimun-plugins/kimun-plugin-specir`), rama mc-m1. Se edita `packages/specir/onto` y `tests/test_plugin.py`; `tests/test_kimun_plugin_suite.py` solo se ejecuta.
- Límites: no crear clases de M3, no ejecutar pruebas del sistema que describe el spec (M6), no recibir el aviso de deskops, no programar la caducidad de aceptaciones por `kimun declare anchors --since` (fuera de SHACL).

AMBIGUEDADES
1. "Cada clase del spec elige su forma con rdfs/subClassOf hacia una de ellas" — el input no indica si la tabla de M1b debe leerse de la tarea task-mc-m1b, que no se incluye; para aplicarla habría que inventar el contenido de esa tabla. Sin embargo, la lista está transcrita en el propio texto, así que la ambigüedad es menor.
2. "Y es extensible: una clase nueva elige su forma con un solo hecho" — no queda claro si la clase inventada debe declarar también rdf/type; el input solo dice "que solo declara rdfs/subClassOf specir.onto/PersonVerified". Habría que inventar si falta el rdf/type.
3. "Lo que exige cada una: ... al menos uno de cada uno" — no se especifica si `evidenced-by` en AnchorVerified es obligatorio o basta con el ancla; el texto lo lista como requisito, pero la forma exacta de `sh/or` queda sin fijar en el input.
4. "Una forma ImplementedElementHasAForm sobre SpecElement" — no indica severidad; el resto de formas usan Violation explícita, pero aquí no se dice. Habría que inventarla.
5. "y que cada parte tenga spec-status implementado (sh/property con sh/path has-part y sh/node...)" — el input pide sh/node sin especificar si la parte se evalúa como nodo anidado o con sh/or; ambigüedad de diseño.

FUTURO
- Redactar el texto de la tabla de M1b y las definiciones de implemented-by, verified-at, spec-status y evidenced-by, que vienen de M1c–M1e y no están en el input.
- Decidir la severidad de ImplementedElementHasAForm y la forma exacta de las restricciones de PersonVerified.
- Decidir si `app.specir/Inventada` debe declarar rdf/type además de subClassOf.

DRY-RUN
Hipotético, sin ejecutar:
- Lecturas: `onto.clj`, `pkg.edn`, `tests/test_plugin.py`, y la estructura de `_declared_workspace` y `_shape_findings`.
- Cambios previstos: añadir cuatro marcadoras, tres relaciones, cuatro formas más la forma general en `onto.clj`; añadir las formas a `:provides :shapes` en `pkg.edn`; añadir un test en `test_plugin.py` con casos positivos, negativos y la clase inventada.
- Dependencias: M1c, M1d y M1e deben estar integradas en la rama mc-m1 (spec-status, Evidence, evidenced-by, implemented-by, verified-at).
- Validaciones futuras: `KIMUN_BIN=... pytest -q tests/test_plugin.py`; `KIMUN_NO_RESIDENT=1 kimun pkg check --lean`; `PYTHONHASHSEED=0 pytest -q tests/test_kimun_plugin_suite.py` (solo ejecución).
