## REFORMULACION

- **Propósito:** comprobar que, al atender una nota `implementa: <id>` de deskops, kimun lleva el elemento a implementado si cumple su forma de verificación y lo deja en por-implementar si no.
- **Resultado:** un test nuevo en `tests/test_plugin.py` con dos `ApiOperation`: `op-ok` (con anclas y evidencia, termina en implementado) y `op-bad` (sin evidencia, queda en por-implementar con una violación `AnchorVerified` en el doctor).
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir`).
- **Límites:** no incluye el código de deskops que envía la nota, ni la guarda SHACL pedida a kimun, ni el envío de notas. Según el guardrail, no se usan mocks ni datos fabricados.

## AMBIGUEDADES

1. "Arma un proyecto con dos ApiOperation, op-ok y op-bad": no se indica cómo se declaran `ApiOperation`, `Evidence` ni las anclas. Habría que inventar la sintaxis.
2. "ancla al docstring de una función en blog/views.py": la función no está nombrada. Habría que elegir una.
3. "evidenced-by a una Evidence": no se dice el id ni el contenido de la `Evidence`.
4. "a través de _ok": `_ok` no está definido en el input. No se sabe si ejecuta el binario real, que exige el guardrail sin mocks.
5. "kimun declare anchors --since <sha>": el TaskDoc no dice de dónde sale el sha. El pill pide `verified-at` del elemento o "<sha de la nota>", pero "El test no manda notas" deja ese sha sin origen.
6. Validation: "KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py" no incluye `PYTHONHASHSEED=0`, que sí aparece en el segundo comando. Además, el pill exige `KIMUN_NO_RESIDENT=1`, que no figura en la validación.
7. "con la violación que lo explica": no se indica qué campo o mensaje debe comprobar el test.

## DRY-RUN

- **Lecturas previstas:** `tests/test_plugin.py` (helpers `_declared_workspace` y `_commit`), `blog/views.py` (función del docstring), y los pasos del pill.
- **Cambios previstos:** una función de test nueva en `tests/test_plugin.py`. No se tocan otros archivos.
- **Flujo hipotético:** declarar el proyecto; para cada operación, `declare anchors --since <sha>`, `doctor`, y si ambos salen limpios, `s/verified-at` y `next --advance --event implement`; comprobar los estados finales y la violación de `op-bad`.
- **Dependencias:** binario de kimun en `KIMUN_BIN`, Python de anaconda, y posiblemente `KIMUN_NO_RESIDENT=1`.
- **Validaciones futuras:** los dos comandos del TaskDoc, sin ejecutarlos aquí.

## FUTURO

- Decidir la sintaxis concreta de `ApiOperation`, `Evidence` y anclas, y la función de `blog/views.py` a usar. Lo decide quien escriba la tarea o el humano responsable.
- Definir el origen del sha y la implementación de `_ok`.
- Si deskops envía la nota real, es un nodo distinto, fuera de este encargo.
