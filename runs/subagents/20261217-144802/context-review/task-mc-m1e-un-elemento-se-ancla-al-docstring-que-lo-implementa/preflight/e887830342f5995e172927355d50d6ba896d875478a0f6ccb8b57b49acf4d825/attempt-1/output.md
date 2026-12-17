## REFORMULACION

- **Propósito:** que un elemento del spec quede anclado al docstring del código que lo implementa, de modo que, si el docstring cambia, el elemento deje de estar verificado hasta que se vuelva a revisar.
- **Resultado:** en `kimun-plugin-specir`, `onto.clj` declara `implemented-by` (ancla `(at "ruta.py" {:docstring "Clase.metodo"})`) y `verified-at` (sha del commit de comprobación). Un elemento está verificado solo si todas sus anclas dan `anchored` según `kimun declare anchors --since <verified-at>`. `mutated` y `missing` cuentan como no verificado. El resultado se calcula en cada consulta y no se guarda. Se añade `blog/views.py` con `PostViewSet.publish` en `tests/fixtures/blog-store`, y el README documenta el comando.
- **Repo:** `../../kimun-plugins/kimun-plugin-specir`, editado directamente. Archivos: `packages/specir/onto`, `tests/test_plugin.py`, `tests/fixtures/blog-store`, `README.md`.
- **Límites:** no cambia `spec-status` ni busca funciones renombradas. No se crea un comando que agregue el resultado; eso va por el inbox de kimun.

## AMBIGUEDADES

1. "`verified-at`, de un elemento al sha del commit en que se comprobó": el input no dice quién escribe ese sha ni cuándo. Para poblarlo habría que inventar un procedimiento de comprobación.
2. "Se tocan … `tests/fixtures/blog-store`" frente a "En un test con un repo git temporal": no queda claro si blog-store es un repo fijo o si el test lo crea temporalmente. Obligaría a inventar la estrategia de fixture.
3. "Agregar a blog-store un blog/views.py con PostViewSet.publish": el input no dice qué elemento de `onto.clj` queda anclado a esa función, así que habría que elegir el identificador del elemento.
4. "las declaraciones del proyecto quedan iguales después de consultar": el input no define qué archivos forman "las declaraciones del proyecto". Sin esa lista no se puede verificar la condición.
5. "KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun": la ruta es fija. Si el binario no existe, el input no dice si el ejecutor debe detenerse o buscar otra ruta, aunque el guardrail pide detenerse ante un bloqueo.

## DRY-RUN

Sin ejecutar nada:

- **Lecturas previstas:** `onto.clj`, `tests/test_plugin.py`, `tests/fixtures/blog-store`, `README.md`, documentación de `kimun declare anchors`, `docs/modelo/deskops.md`.
- **Cambios previstos:** añadir `implemented-by` y `verified-at` en `onto.clj`; crear `blog/views.py` con el docstring de `PostViewSet.publish`; añadir pruebas para cambio de cuerpo (`anchored`), de docstring (`mutated`) y de nombre (`missing`); documentar el comando en el README.
- **Dependencias:** tarea `task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios` completada; binario de kimun disponible; repo git utilizable.
- **Validaciones futuras:** `pytest tests/test_plugin.py` con `KIMUN_BIN`; `kimun pkg check --lean`; `pytest tests/test_kimun_plugin_suite.py` desde specIR con `PYTHONHASHSEED=0`.

## FUTURO

- Crear el commit en `kimun-plugin-specir` y citarlo en `references`.
- Crear el MaterializationContractDoc con `deskops add materialization`.
- Decidir si el comando unificado se pide por el inbox de kimun.
- Decidir la resolución de las ambigüedades 1 a 5 antes de ejecutar.
- Decidir el cierre de la tarea y el paso de `status` a `done`.
