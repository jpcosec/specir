## REFORMULACION

- **Propósito:** un elemento del spec solo puede marcarse como implementado si cumple la forma de verificarse que declara su clase.
- **Resultado:** en `onto.clj` del plugin, una relación `verified-by-form` por clase y una forma SHACL por forma de verificarse (severidad Violation, aplicada a elementos con `spec-status` implementado). Un test muestra, para cada forma, un elemento que cumple y otro que viola.
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir`), editado directamente.
- **Límites:** se tocan `packages/specir/onto` y `tests/test_plugin.py`. Quedan fuera ejecutar las pruebas del sistema que describe el spec y recibir el aviso de deskops (M6). Si algo de la tabla no es expresable en SHACL, se anota con `deskops edit task` en `summary` y se para.

## AMBIGUEDADES

1. "la tabla clase por clase de docs/modelo/deskops.md (entrega de M1b)": el contenido de la tabla no está en el input, así que el ejecutor tendría que inventar qué clases y formas contiene.
2. "Para ancla: al menos un implemented-by, un verified-at y un evidenced-by": el input no define qué es un "ancla" ni qué valores toma `spec-status` para "implementado".
3. "una materialización hacia el archivo de test del plugin": el Scope nombra `tests/test_plugin.py`, pero el Done When cita `tests/test_kimun_plugin_suite.py` como evidencia. No queda claro cuál es el destino de la materialización.
4. "commit en el plugin citado como kimun-plugin-specir:<sha>": el sha es un marcador sin valor concreto ni mensaje o rama indicados.
5. "Fuera: ejecutar las pruebas del sistema que el spec describe" frente a la validación "tests/test_kimun_plugin_suite.py": no está claro si ese suite pertenece a las pruebas del sistema excluidas o a las del plugin que sí se corren.

## DRY-RUN

- **Lecturas:** `docs/modelo/deskops.md` (tabla), `desk/drawer/plans/modelo-coherente/README.md`, `onto.clj`, `tests/test_plugin.py`, y los elementos ya producidos por M1b–M1e (`evidenced-by`, `implemented-by`, `verified-at`, `spec-status`).
- **Cambios previstos:** añadir `verified-by-form` por clase en `onto.clj`; añadir una forma SHACL por forma de verificarse con severidad Violation; añadir tests en `test_plugin.py` con un caso que cumple y otro que viola por forma.
- **Dependencias:** M1b, M1c, M1d y M1e completados; binario `kimun` disponible.
- **Validaciones futuras:** `KIMUN_BIN=... python -m pytest -q tests/test_plugin.py`; `KIMUN_NO_RESIDENT=1 kimun pkg check --lean`; `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`.

(Hipotético: nada de lo anterior se ha ejecutado.)

## FUTURO

- Un ejecutor futuro produciría el commit y la materialización una vez resueltas las ambigüedades 3 y 4.
- Un humano decidiría si una entrada de la tabla no es expresable en SHACL y, en ese caso, el registro con `deskops edit task`.
- El nodo M6 se ocuparía de las pruebas del sistema y del aviso de deskops.
