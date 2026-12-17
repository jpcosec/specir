## REFORMULACION

- **Propósito:** poder declarar que un elemento del modelo (hoy, una función o una InterfaceScreen) migra a otro lugar, y documentar varias versiones de una interfaz.
- **Resultado:** el spec indica qué versión está vigente, cuál viene después y qué reemplaza a qué, usando `prov/wasRevisionOf` (entre versiones) y `dcterms/isReplacedBy` (de la vieja a la nueva). Se añade `retirement-reason` en `onto.clj`, dos reglas de severidad `Violation` y la vista `open-migrations` en `views.clj`.
- **Repo:** `kimun-plugin-specir`, en `../../kimun-plugins/kimun-plugin-specir` desde la raíz de specIR. Se editan `packages/specir/onto`, `packages/specir/views` y `tests/test_plugin.py`.
- **Límites:** no se migra código real. Depende de `task-mc-m1f-implementado-exige-comprobacion`.

## AMBIGUEDADES

1. "una función está en un lugar y va a migrar a otro" frente a "dos versiones de una InterfaceScreen conviven". No queda claro si el alcance cubre funciones, InterfaceScreens o cualquier elemento. Obligaría a inventar el tipo de elemento de los tests y de las reglas.
2. "dos formas de severidad Violation: un elemento retirado tiene isReplacedBy o retirement-reason". No se dice si son dos reglas separadas ni cómo se nombran. Obligaría a inventar los identificadores de las reglas.
3. "si tiene isReplacedBy, el reemplazo está implementado". No se define cómo se detecta "implementado" (¿campo `status`?, ¿existencia de código?). Obligaría a inventar el criterio.
4. "con el mismo tipo de declaración que piece-deps". La forma de esa declaración no aparece en el input. Obligaría a inventar la estructura de `open-migrations`.
5. "Usar términos que ya están en kimun resources/kimun/vocab". El input afirma que existen, pero no indica si deben verificarse. Si no existen, habría que inventar su definición.
6. "KIMUN_NO_RESIDENT=1 kimun pkg check --lean" y "PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py" no indican en qué directorio se ejecutan. Done When sitúa ese archivo en specIR, pero el comando no hace `cd`.
7. "citado en references como kimun-plugin-specir:<sha>". No se especifica el formato exacto de la entrada en `references`.

## DRY-RUN

Hipotéticamente, un ejecutor futuro haría esto sin ejecutar nada ahora:

- **Lecturas:** el TaskDoc, `docs/modelo/README.md`, `docs/modelo/deskops.md`, `resources/kimun/vocab`, `onto.clj`, `views.clj`, `tests/test_plugin.py`, y la vista `piece-deps` como referencia.
- **Cambios previstos:** añadir `retirement-reason` (texto) y las reglas de `Violation` en `onto.clj`; añadir `open-migrations` en `views.clj`; escribir en `test_plugin.py` un caso con dos versiones de una InterfaceScreen y comprobar que la vista las muestra y que retirar la vieja sin reemplazo implementado produce `Violation`.
- **Dependencias:** `task-mc-m1f` cerrada; binario de kimun en `KIMUN_BIN`.
- **Validaciones futuras:** los tres comandos de Validation (pytest del plugin, `pkg check --lean`, suite de specIR), la comprobación de `kimun doctor` y, al cerrar, el commit y el MaterializationContractDoc con `target_identity` `kimun-plugin-specir:tests/test_plugin.py`.

## FUTURO

- Decidir el tipo de elemento que cubre el alcance (ambigüedad 1).
- Fijar el criterio de "implementado" y el nombre de las reglas (ambigüedades 2 y 3).
- Confirmar la forma de la declaración `piece-deps` y el directorio de ejecución de los comandos (ambigüedades 4 y 6).
- Crear el commit y el MaterializationContractDoc, que deciden el ejecutor y un humano al cerrar.
