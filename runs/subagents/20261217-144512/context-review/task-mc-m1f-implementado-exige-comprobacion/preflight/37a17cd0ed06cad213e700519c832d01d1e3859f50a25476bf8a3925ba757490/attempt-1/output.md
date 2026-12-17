## REFORMULACION

**Propósito:** que un elemento solo pueda marcarse como implementado si cumple la forma de verificarse que declara su clase, comprobado por SHACL en el plugin kimun-plugin-specir.

**Resultado:** en `packages/specir/onto/onto.clj`, una relación `verified-by-form` por clase y una forma SHACL por forma de verificarse (severidad Violation, aplicada a elementos con `spec-status` implementado). En `tests/test_plugin.py`, para cada forma de verificarse, un elemento que cumple y otro que viola. Cierre con commit en `kimun-plugin-specir:<sha>`.

**Repo:** `../../kimun-plugins/kimun-plugin-specir`, editado directamente.

**Límites:** no ejecutar las pruebas del sistema que describe el spec ni recibir el aviso de deskops (M6). Sí se corren las pruebas del plugin.

## AMBIGUEDADES

1. "la tabla clase por clase de docs/modelo/deskops.md": el contenido de la tabla no está en el input. Obligaría a inventar las clases y sus formas de verificarse.
2. "Para ancla: al menos un implemented-by, un verified-at y un evidenced-by": el input no define qué clase es "ancla" ni cómo se identifica.
3. "tests/test_kimun_plugin_suite.py como evidencia de tests": el alcance solo toca `onto` y `tests/test_plugin.py`, y la validación ejecuta ese archivo. No se sabe si existe o si hay que crearlo.
4. "Entradas: ... M1d ... M1c": `depends_on` solo declara M1b y M1e. Las entradas de M1c y M1d no están declaradas como dependencias.
5. "un elemento que cumple y otro que viola": el input no indica cómo construir esos elementos de prueba. Hacerlo sin datos reales obligaría a fabricar fixtures, lo que el guardrail de pills prohíbe sin detenerse.
6. "una materialización hacia el archivo de test del plugin": el término no se define y no hay criterio para su contenido.

## DRY-RUN

Hipotético, sin ejecutar nada.

- **Lecturas:** `docs/modelo/deskops.md` (tabla clase por clase), `onto.clj`, `tests/test_plugin.py`, y la lista de relaciones de M1b–M1e.
- **Cambios previstos:** añadir relaciones `verified-by-form` en `onto.clj`; añadir una forma SHACL por forma de verificarse con su condición de severidad y de ancla; añadir casos de prueba que cumplen y violan en `tests/test_plugin.py`.
- **Dependencias:** binario `kimun` en `/home/jp/proyectos/kimun/bin/kimun`, `pytest`, y `kimun pkg check`.
- **Validaciones futuras:**
  - `KIMUN_BIN=... python -m pytest -q tests/test_plugin.py`
  - `KIMUN_NO_RESIDENT=1 kimun pkg check --lean`
  - `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`

## FUTURO

- Un humano debe decidir qué hacer con las filas de la tabla que SHACL no pueda expresar, y si se usa `deskops edit task` para anotarlas y parar.
- Un humano debe decidir si `test_kimun_plugin_suite.py` se crea o ya existe.
- Un humano debe decidir si M1c y M1d se añaden a `depends_on`.
- El ejecutor debe producir el `<sha>` del commit y la materialización al cerrar.
