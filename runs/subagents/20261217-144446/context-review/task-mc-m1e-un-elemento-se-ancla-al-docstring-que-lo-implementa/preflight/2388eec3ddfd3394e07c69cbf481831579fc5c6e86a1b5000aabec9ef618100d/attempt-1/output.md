## REFORMULACION

- **Propósito:** que los elementos del spec de specIR queden anclados a los docstrings que los implementan, de modo que un cambio de docstring o un renombre se detecte como pérdida de verificación.
- **Resultado:** en `onto.clj` se registran `implemented-by` (elemento → `(at "ruta.py" {:docstring "Clase.metodo"})`) y `verified-at` (elemento → sha). Un elemento está verificado si todas sus anclas dan `anchored` en `kimun declare anchors --since <verified-at>`. Se agrega `blog/views.py` con `PostViewSet.publish` a blog-store y el README documenta el comando.
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir`), editado directamente. Toca `packages/specir/onto`, `tests/test_plugin.py`, `tests/fixtures/blog-store` y `README.md`.
- **Límites:** no cambia `spec-status`, no crea un comando agregador propio y no busca funciones renombradas.

## AMBIGUEDADES

1. «Se sabe qué elementos del spec están anclados y cuáles dejaron de estar verificados»: no indica dónde se persiste el resultado de la verificación. Obligaría a inventar un almacenamiento.
2. «el elemento está verificado si todas sus anclas dan anchored»: no dice qué pasa con un elemento sin anclas.
3. «es kimun declare anchors --since <verified-at>»: no especifica el formato de salida ni cómo asociar resultados a elementos. Obligaría a inventar un parser.
4. «un test con un repo git temporal»: no dice en qué archivo vive. Puede ser `tests/test_plugin.py` o `tests/test_kimun_plugin_suite.py`, que está en specIR.
5. «las declaraciones del proyecto quedan iguales después de consultar»: no define cómo capturar el estado previo para comparar.
6. «(b) commit, citado en references como kimun-plugin-specir:<sha>»: el sha no existe antes del commit y no se indica quién ni cuándo escribe la referencia en el TaskDoc.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** este TaskDoc, `docs/modelo/deskops.md`, el README del plan, `onto.clj` bajo `packages/specir/onto`, `tests/test_plugin.py` y `tests/fixtures/blog-store`.
- **Cambios previstos:** `onto.clj` con `implemented-by` y `verified-at`; `blog/views.py` con `PostViewSet.publish` y su docstring; un test temporal con tres casos (cuerpo → anchored, docstring → mutated, renombre → missing) más la comprobación de que las declaraciones no cambian; el comando documentado en el README; un commit en el repo del plugin.
- **Dependencias:** tarea `task-mc-m1d` cerrada; binario `kimun` en `/home/jp/proyectos/kimun/bin/kimun` con el subcomando `declare anchors`; pytest.
- **Validaciones futuras:** `pytest -q tests/test_plugin.py` con `KIMUN_BIN`; `kimun pkg check --lean`; `PYTHONHASHSEED=0 pytest -q tests/test_kimun_plugin_suite.py`; el MaterializationContractDoc creado.

## FUTURO

- Decidir si un comando agregador propio se pide por el inbox de kimun.
- Crear el MaterializationContractDoc con `deskops add materialization`.
- Decidir cómo y cuándo se registra el sha del commit en `references`.
- Cualquier cambio de `spec-status` queda fuera de alcance y es decisión humana.
