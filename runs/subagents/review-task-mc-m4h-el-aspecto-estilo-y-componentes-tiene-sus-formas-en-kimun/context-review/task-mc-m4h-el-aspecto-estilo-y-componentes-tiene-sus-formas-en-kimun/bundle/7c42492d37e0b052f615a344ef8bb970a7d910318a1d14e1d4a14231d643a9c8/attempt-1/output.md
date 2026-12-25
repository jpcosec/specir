## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir modele estilo y componentes con formas SHACL que validen su buena formación.
- **Resultado:** en `onto.clj`, las clases `DesignToken`, `Skin` y `TokenValue`, el esquema `Tokens`, las relaciones `value-of`, `in-skin` y `uses-token`, y cuatro formas: `TokenIsInTheScheme`, `TokenValueIsComplete`, `ComponentStylesWithTokens` y `ComponentIsUsed`. Además, `pkg.edn` con esas formas en `:provides :shapes`, un test que cumple y viola cada forma, y `pkg check --lean` en ok.
- **Repo:** kimun-plugin-specir (`packages/specir/onto/`, `tests/test_plugin.py`).
- **Límites:** no leer CSS de graph_ui ni tocar otros aspectos; no cambiar las aserciones de tests existentes.

## AMBIGUEDADES

1. "severidad Warning en la propiedad (no en el NodeShape…)": no se indica la sintaxis de kimun para severidad a nivel de propiedad. Habría que inventarla.
2. "Es el mismo patrón que PolicyGovernsSomething": esa forma no está en los archivos listados. Habría que inferirla.
3. "armado como test_policies_and_business_aspect (filtro por nombre de forma)": ese test y su filtro no figuran en `files`. Habría que suponer su estructura.
4. "scripts/refresh_manifests.py desde la raíz del plugin": el script no aparece en `files`. No se sabe si existe ni cómo invocarlo.
5. "Si test_each_knowledge_group_has_its_class u otro test existente… empieza a avisar": no se confirma que esos tests existan ni qué datos usan. Habría que decidir a ciegas qué instancia agregar.
6. "comp-raro con uses-token a un Handler": no consta que la clase `Handler` exista en `onto.clj`.
7. "pills: []" y "atoms: []", mientras el ritual de ejecución pide "bind the relevant pills": no hay pills que ligar desde el input.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** `onto.clj` (bloque de `InterfaceComponent`, `PolicyGovernsSomething`, `Handler`), `pkg.edn`, `tests/test_plugin.py` (plantilla de política y tests de conocimiento y verdict).
- **Cambios previstos:** añadir clases, esquema, relaciones y cuatro `NodeShape`; actualizar `:provides :shapes` en `pkg.edn`; añadir `test_style_and_components_aspect` con casos que cumplen y violan.
- **Dependencias:** `InterfaceComponent`, `InterfaceInstance` e `instance-of` ya existen.
- **Validaciones futuras:** `pytest -k "style_and_components or knowledge or verdict"` con `KIMUN_BIN`; `kimun pkg check --lean --format json` con `"ok": true`; `test_spec_verdict_over_an_sldb_store` sin cambios.

## FUTURO

- Un humano decide si el borrador de Design Tokens Community Group basta como fuente del formato, dado que la tarea lo toma por referencia.
- Un humano decide si aceptar un cambio en los datos de un test existente si empieza a avisar.
- Otro nodo debe ubicar `PolicyGovernsSomething`, `test_policies_and_business_aspect` y `refresh_manifests.py` para resolver las ambigüedades 1 a 4.
