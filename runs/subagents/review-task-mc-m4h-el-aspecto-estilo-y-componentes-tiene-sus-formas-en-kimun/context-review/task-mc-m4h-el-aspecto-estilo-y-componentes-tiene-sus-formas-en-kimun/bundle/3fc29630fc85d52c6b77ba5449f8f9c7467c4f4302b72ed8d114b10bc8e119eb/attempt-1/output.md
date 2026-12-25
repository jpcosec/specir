**REFORMULACION**
- **Propósito:** que la ontología de kimun-plugin-specir describa estilo (tokens, skins, valores) y bibliotecas de componentes bien formadas, mediante formas SHACL nuevas.
- **Resultado:** en `onto.clj`, las clases DesignToken, Skin y TokenValue, el esquema Tokens, las relaciones value-of, in-skin y uses-token, y cuatro formas (TokenIsInTheScheme, TokenValueIsComplete, ComponentStylesWithTokens, ComponentIsUsed). `pkg.edn` las declara en `:provides :shapes`. Un test cubre un caso que cumple y otro que viola cada forma.
- **Repo:** kimun-plugin-specir (`../../kimun-plugins/kimun-plugin-specir`).
- **Límites:** no leer CSS de graph_ui, no tocar otros aspectos, no cambiar aserciones de tests existentes.

**AMBIGUEDADES**
1. "Si test_each_knowledge_group_has_its_class u otro test existente declara un InterfaceComponent sin instancia y empieza a avisar, se agrega la instancia a sus datos". El test no se entrega. Forzaría a suponer si existe, dónde están sus datos y cuál es la instancia correcta.
2. "Los componentes ya existen (InterfaceComponent, InterfaceInstance, instance-of, con la forma InstanceIsOfAComponent)". No se entrega `onto.clj`. Forzaría a suponer la forma exacta y el punto de inserción "junto a InterfaceComponent".
3. "rdfs/comment: un valor de diseño con nombre ... según el formato del Design Tokens Community Group". No se dice cómo mapear `$type` y `$value` a propiedades ni cuál es el texto del comentario. Forzaría a decidir el modelo de atributos.
4. "value literal: usar rdf/value". No se aclara si `rdf/value` es una relación de kimun o una propiedad integrada. Forzaría a inferir la sintaxis de declaración.
5. "pkg.edn (a mano: :provides :shapes)". No aparece el formato del vector. Forzaría a copiar de un patrón que no se entrega.
6. La pill "No escribir pruebas que solo comparan con un literal inline" choca con los casos "Cumple/Viola" armados de forma inline. No se dice si deben usar `tests/fixtures/` reales. Forzaría a elegir entre romper la pill o inventar un fixture.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** `onto.clj` junto a InterfaceComponent; `pkg.edn`; `tests/test_plugin.py` (plantilla `test_policies_and_business_aspect`).
- **Cambios previstos:** 3 clases, 1 individuo Tokens, 3 relaciones, 4 NodeShapes, 4 entradas en `:provides :shapes`, 1 test con dos casos por forma.
- **Dependencias:** `scripts/refresh_manifests.py` desde la raíz del plugin; `KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun`.
- **Validaciones futuras:** `pytest -k "style_and_components or knowledge or verdict"`; `kimun pkg check --lean --format json` con `"ok": true`; `test_spec_verdict_over_an_sldb_store` sin cambios.

**FUTURO**
- Otro nodo (extractor de CSS de graph_ui) decide los valores reales de los skins.
- Un humano decide si ComponentIsUsed queda en Warning o pasa a Error.
- Un humano aprueba el reporte si hay que modificar datos de un test existente.
- Otro nodo consolida M4 tras M4f y M4h.
