**REFORMULACION**
- **Propósito:** que la ontología de kimun-plugin-specir describa qué es un estilo y una biblioteca de componentes bien formados (aspecto M4h dentro de M4).
- **Resultado:** clases DesignToken, Skin y TokenValue; relaciones value-of, in-skin y uses-token; cuatro NodeShapes (TokenIsInTheScheme, TokenValueIsComplete, ComponentStylesWithTokens, ComponentIsUsed) listados en pkg.edn; un test con un caso que cumple y otro que viola por cada forma; `pkg check --lean` con ok true.
- **Repo:** kimun-plugin-specir (onto.clj, pkg.edn, tests/test_plugin.py).
- **Límites:** no leer CSS de graph_ui; no tocar otros aspectos; test_spec_verdict_over_an_sldb_store sin cambios.

**AMBIGUEDADES**
1. "value literal: usar rdf/value." No fija el tipo de dato. Obliga a inventar si el valor es string, color o un xsd concreto.
2. "según el formato del Design Tokens Community Group ... (nombre, $type, $value)". No hay propiedad definida para `$type`. Obliga a inventar una relación o a omitirla.
3. "Es el mismo patrón que PolicyGovernsSomething." El patrón no está en el input. Obliga a reconstruirlo desde otro archivo.
4. "(a mano: :provides :shapes; luego scripts/refresh_manifests.py desde la raíz del plugin)" frente al paso 2, que solo dice "a mano". No indica si refresh corre antes de `pkg check`. Obliga a decidir el orden.
5. "si test_each_knowledge_group_has_its_class ... empieza a avisar, se agrega la instancia a sus datos". No dice qué instancia ni qué datos. Obliga a inventar el contenido.
6. "KIMUN_NO_RESIDENT=1". No se define su efecto. Obliga a suponerlo.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** onto.clj (zona de InterfaceComponent), pkg.edn, tests/test_plugin.py (plantilla test_policies_and_business_aspect y tests de conocimiento y veredicto).
- **Cambios previstos:** onto.clj: 3 clases nuevas, el ConceptScheme Tokens, 3 relaciones y 4 NodeShapes. pkg.edn: 4 entradas en :provides :shapes. tests/test_plugin.py: 1 test con 4 casos que cumplen y 4 que violan.
- **Dependencias:** binario kimun en KIMUN_BIN, pytest, Python.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "style_and_components or knowledge or verdict"`; `kimun pkg check --lean --format json` con "ok": true; test de veredicto sin cambios.

**FUTURO**
- Decisión de JP sobre cómo modelar `$type` y el tipo del valor (ambigüedades 1 y 2).
- Decisión de JP sobre si ComponentIsUsed como Warning basta para la biblioteca.
- Decisión de JP sobre qué instancia agregar si se activa el test de conocimiento (ambigüedad 5).
- Otro nodo: el extractor de CSS de graph_ui, fuera de alcance, que produciría Skin y TokenValue.
