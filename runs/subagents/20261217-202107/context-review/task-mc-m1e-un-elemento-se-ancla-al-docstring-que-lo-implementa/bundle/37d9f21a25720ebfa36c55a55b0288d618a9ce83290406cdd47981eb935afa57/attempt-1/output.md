## REFORMULACION
- **Propósito:** que cada elemento del spec anclado a un docstring indique si sigue verificado, sin copiar código al spec.
- **Resultado:** en onto.clj, las relaciones `implemented-by` (objeto) y `verified-at` (propiedad); un ancla con `at`; un test de cuatro casos (solo cuerpo cambiado → anchored, docstring → mutated, función renombrada → missing, git status limpio); y el README con `kimun declare anchors --since SHA` y la regla de verificación.
- **Repo:** kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir).
- **Límites:** no cambia spec-status, no busca funciones renombradas, no crea un comando propio y no escribe `verified-at` (lo hace M6).

## AMBIGUEDADES
1. "Acá verified-at se declara a mano; quien lo escribirá solo es la comprobación de M6." No dice si el test debe dejar `verified-at` poblado o solo declarado. Obligaría a inventar el valor o el momento de escritura.
2. "el sha del commit en que se comprobó" y "kimun declare anchors --since SHA": no indica qué SHA se pasa a `--since` en el test (el de `_commit` o el guardado en `verified-at`).
3. "tests/test_kimun_plugin_suite.py de specIR" aparece en Done When, pero Scope no lo lista y Validation lo ejecuta desde specIR. No queda claro si se modifica o solo se corre.
4. "_declared_workspace ... _commit, que ya existe": no indica en qué módulo están los helpers. Obligaría a inventar la ruta de importación.
5. "citado en references como repo-kimun-plugin-specir:<sha>": el sha no existe antes del cierre. No dice cuándo se cita ni quién lo escribe.
6. La pill indica "No correr la suite completa en una micro", pero Validation incluye `tests/test_kimun_plugin_suite.py` en esta tarea. No queda claro si esa suite corre aquí o solo al cerrar la fase.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** TaskDoc, pills de specIR y kimun, onto.clj, tests/test_plugin.py, README.md, el helper `at` de kimun y los helpers `_declared_workspace` y `_commit`.
- **Cambios previstos:** dos relaciones en onto.clj; un test de cuatro casos en tests/test_plugin.py sobre un repo temporal; comando y regla en README.md.
- **Dependencias:** binario kimun en KIMUN_BIN; m1d cerrada (`depends_on`).
- **Validaciones futuras:** los tres comandos de Validation; `python3 scripts/refresh_manifests.py`; git status limpio en el proyecto temporal; `deskops add materialization` después del commit.

## FUTURO
- M6 escribirá `verified-at` con la comprobación real.
- Un humano decide el commit de cierre, el sha a citar y la materialización.
- El cierre pasa por ritual-closeout. La suite completa en la integración de fase es decisión de quien planifica.
