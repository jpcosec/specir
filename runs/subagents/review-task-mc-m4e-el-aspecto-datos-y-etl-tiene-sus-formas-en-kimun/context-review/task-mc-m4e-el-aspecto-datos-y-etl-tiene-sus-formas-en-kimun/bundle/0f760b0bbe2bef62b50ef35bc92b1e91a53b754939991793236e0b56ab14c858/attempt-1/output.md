## REFORMULACION

- **Propósito:** que la ontología de kimun-plugin-specir describa un flujo de datos bien formado: un ETL es un `prov:Activity` que lee y produce `Table` (equivalente a `dcat:Dataset`), validado con formas SHACL.
- **Resultado:** clase `DataJob`, `closeMatch` entre `Table` y `dcat/Dataset`, formas `DataJobReadsTables`, `DataJobProducesTables` y `WriteReachesStoredData`, `pkg.edn` actualizado, y `test_data_and_etl_aspect` con un caso que cumple y otro que viola cada forma. `pkg check --lean` debe dar ok.
- **Repo:** kimun-plugin-specir (`packages/specir/onto/`, `tests/test_plugin.py`).
- **Límites:** sin extractores de ETL ni otros aspectos. `test_spec_verdict_over_an_sldb_store` no cambia.

## AMBIGUEDADES

1. "según lo acepte kimun. Si no lo acepta, reportarlo con la salida": no define si el `sh/or` va dentro de `sh/node` o en la propiedad, así que obliga a elegir la forma sintáctica.
2. "`prov ya está`" y "`[vocab.dcat :as dcat]`": no confirma el alias de `prov` ni la ruta de `dcat`, así que obliga a asumir el `:require`.
3. "versión \"1.0.0\" como los demás": no muestra las versiones de los demás, así que obliga a asumir.
4. "armado como test_architecture_aspect": ese test no aparece en el input, así que obliga a inventar su estructura y sus helpers.
5. "Afirma solo sobre las formas nuevas, filtrando por su nombre" y "Violation DataJobReadsTables": no dice el formato de `Violation` ni cómo filtrar, así que obliga a inventar ambos.
6. "junto a la clase Table", "SpecElement", "DomainEntity", "DomainOperation", "Handler": el input da por existentes estos nombres en `onto.clj`, pero no lo confirma.
7. "pills: []" y "atoms: []" frente a "bind the relevant pills" del ritual: no hay nada ligado y no dice si debe ligarse algo.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** `onto.clj`, `pkg.edn`, `tests/test_plugin.py`, `scripts/refresh_manifests.py` y el test `test_architecture_aspect` existente.
- **Cambios previstos:** añadir el `require` de dcat; el `closeMatch` Table–Dataset; la clase `DataJob`; las formas `IsADomainEntity` e `IsATable` y las tres formas nuevas; en `pkg.edn`, dcat en `:requires` y las formas en `:provides :shapes`; regenerar el sha256; un test con tres casos que cumplen y tres que violan.
- **Dependencias:** `task-mc-m4-todos-los-aspectos` y `task-mc-m4d-…` (en `references`); el binario `KIMUN_BIN`.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py -k "data_and_etl or architecture or verdict"` y `kimun pkg check --lean --format json` con `"ok": true`.

## FUTURO

- Decidir la forma del `sh/or` si kimun la rechaza (lo decide un humano o un nodo de decisión).
- Cerrar la tarea (commit y estado) en `ritual-closeout`, no en este nodo.
- Si los nombres de clases de `onto.clj` no existen, hace falta otro nodo que los cree o los corrija.
