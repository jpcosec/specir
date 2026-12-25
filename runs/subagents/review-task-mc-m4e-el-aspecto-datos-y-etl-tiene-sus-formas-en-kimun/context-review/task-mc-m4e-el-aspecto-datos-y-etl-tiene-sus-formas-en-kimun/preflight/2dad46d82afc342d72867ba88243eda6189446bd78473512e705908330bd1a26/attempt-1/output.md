## REFORMULACION

- **Propósito:** Añadir a `kimun-plugin-specir` la forma de un flujo de datos bien formado (ETL), modelado como `prov:Activity` que lee y produce `Table`, con formas SHACL y tests que cumplen y violan cada forma nueva.
- **Resultado:** En `onto.clj`, la clase `DataJob`, el `closeMatch` Table→dcat:Dataset y tres NodeShapes (`DataJobReadsTables`, `DataJobProducesTables`, `WriteReachesStoredData`). En `pkg.edn`, dcat en `:requires` y las formas en `:provides :shapes`. En `tests/test_plugin.py`, `test_data_and_etl_aspect` con casos que cumplen y violan. `pkg check --lean` da `ok: true`.
- **Repo:** `kimun-plugin-specir` (ruta absoluta indicada en Validation).
- **Límites:** No incluye extractores de ETL ni los demás aspectos. No cambia `test_spec_verdict_over_an_sldb_store`.

## AMBIGUEDADES

1. "dentro de sh/node o en la propiedad, según lo acepte kimun. Si no lo acepta, reportarlo con la salida." No se fija la forma de `sh/or` ni qué hacer si kimun no la admite. Obligaría a elegir una variante sin criterio, o a dejar la forma incompleta.
2. "Afirma solo sobre las formas nuevas, filtrando por su nombre." No se dice cómo se filtra la salida del validador ni con qué campo se identifica la forma en el resultado. Obligaría a inventar el formato de aserción.
3. "job-mudo con prov/generated a un Handler", "op-mala con writes a un Handler", "DomainOperation", "DomainEntity", "SpecElement". No se indica que existan en el plugin. Obligaría a suponer que están definidas.
4. "refresh_manifests.py" en "python3 scripts/refresh_manifests.py". No se dice en qué repo está ni desde qué directorio se ejecuta. Obligaría a suponer el cwd.
5. "vocab.dcat :as dcat] si falta". No se verifica si el vocabulario ya existe en kimun. Obligaría a decidir si se crea o no.

## DRY-RUN

Sin ejecutar nada.

- **Lecturas previstas:** `onto.clj` (require, clase Table), `pkg.edn`, `tests/test_plugin.py`, `scripts/refresh_manifests.py`.
- **Cambios previstos:** añadir `closeMatch`, `DataJob` y tres NodeShapes en `onto.clj`; editar `:requires` y `:provides :shapes` en `pkg.edn`; añadir `test_data_and_etl_aspect` con cuatro casos que cumplen y tres que violan; regenerar el sha256 con el script.
- **Dependencias:** binario `kimun` en `/home/jp/proyectos/kimun/bin/kimun`, soporte de `sh/or` en kimun, y existencia de las clases citadas en la ambigüedad 3.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "data_and_etl or architecture or verdict"` con las variables indicadas, y `kimun pkg check --lean --format json` con `ok: true`.

## FUTURO

- Un humano decide si se acepta el fallback si kimun no soporta `sh/or`, porque cambiaría el criterio de "done".
- Un humano decide la fuente de verdad de las clases de la ambigüedad 3 si no existen aún.
- El nodo de ejecución hace los cambios y el script de sha256.
