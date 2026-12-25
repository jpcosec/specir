## REFORMULACION

- **Propósito:** probar que una nota de deskops que implementa un `<id>`, atendida con el pill de procedimiento, lleva ese elemento a *implementado* si cumple y lo deja *por-implementar* si no cumple.
- **Resultado:** un test nuevo en `tests/test_plugin.py` que recorre el camino completo hasta el estado del elemento en kimun, con dos `ApiOperation` (`op-ok` con evidencia y ancla, `op-bad` sin evidencia).
- **Repo:** `kimun-plugins/kimun-plugin-specir`, ruta relativa `../../kimun-plugins/kimun-plugin-specir` desde la raíz de specIR.
- **Límites:** fuera el código de deskops que envía la nota y la guarda SHACL pedida a kimun (nota 20261217-204624). El test no envía notas; la nota es el disparador simulado.

## AMBIGUEDADES

1. "El procedimiento es el pill pill-pill-procedimiento-atender-un-aviso-implementa-de-deskops" y "sigue los pasos 1 a 3 del pill". El contenido del pill no está en el input, así que no se sabe qué hacen exactamente esos pasos.
2. "Un test nuevo... con _declared_workspace y _commit, que ya existen". No se dan firmas ni comportamiento de estos helpers, ni de `_ok`.
3. "ancla al docstring de una función en blog/views.py". No se indica qué función, lo que obligaría a elegirla.
4. "evidenced-by a una Evidence". No se especifica el contenido ni el formato de la Evidence.
5. "kimun declare anchors --since <sha>". No se indica qué sha usar.
6. "verified-at". No se dice el valor ni el formato esperado.
7. "con una violación de la forma de AnchorVerified en el doctor". No se describe la forma de la violación esperada.
8. "PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py". Aparece en Validation pero no en Done When, y no se dice si debe pasar para cerrar.

## DRY-RUN

- **Lecturas previstas:** el documento de la tarea, `tests/test_plugin.py` (helpers `_declared_workspace`, `_commit`, `_ok`), el pill de procedimiento, y `blog/views.py` para localizar el docstring.
- **Cambios previstos:** una función de test nueva en `tests/test_plugin.py` que construye el proyecto con `op-ok` y `op-bad`, y ejecuta el flujo por `_ok`: `kimun declare anchors --since <sha>`, `kimun doctor`, y si está limpio, `verified-at` y `kimun next <id> --advance --event implement`.
- **Dependencias:** binario `kimun` en `/home/jp/proyectos/kimun/bin/kimun` (vía `KIMUN_BIN`), Python con pytest, y los helpers existentes.
- **Validaciones futuras:** `KIMUN_BIN=... python -m pytest -q tests/test_plugin.py`, con el resultado esperado de `op-ok` en *implementado*, `op-bad` en *por-implementar* y la violación de AnchorVerified en el doctor. La suite completa iría después, con `PYTHONHASHSEED=0`.

## FUTURO

- Decidir si la suite `test_kimun_plugin_suite.py` debe pasar para cerrar la tarea.
- Decidir si la guarda SHACL de kimun es prerrequisito de este test.
- Implementar el lado de deskops que programa el envío de la nota (fuera de alcance aquí).
- Un humano decide el cierre de la tarea una vez verificado el resultado.
