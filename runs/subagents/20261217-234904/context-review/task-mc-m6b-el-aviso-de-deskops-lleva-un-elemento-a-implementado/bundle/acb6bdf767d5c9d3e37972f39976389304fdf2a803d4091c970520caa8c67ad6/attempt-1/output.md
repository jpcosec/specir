## REFORMULACION

- **Propósito:** probar que una nota `implementa: <id>` de deskops lleva el elemento a `implementado` si cumple su forma de verificación, y lo deja en `por-implementar` si no cumple.
- **Resultado:** un test nuevo, `test_a_deskops_notice_takes_an_element_to_implemented`, que recorre el procedimiento del pill sobre dos `ApiOperation` (`op-ok` cumple, `op-bad` no).
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir` desde la raíz de specIR), archivo `tests/test_plugin.py`.
- **Límites:** no se tocan el código de deskops, la guarda SHACL pedida a kimun ni las notas reales. El test no envía notas.

## AMBIGUEDADES

1. "ev-1 es una Evidence": no se dice su forma ni su fuente. Obligaría a inventar los campos de `Evidence`.
2. "dos ApiOperation por-implementar con origen 'declarado'": no se da la sintaxis de `domain.clj` ni los nombres de los atributos de estado y origen. Obligaría a inventar el documento completo.
3. "escribir verified-at con el sha en el domain.clj y hacer _commit": el sha guardado con `git rev-parse HEAD` antes del commit no puede contener el commit que lo escribe. No se indica qué sha usar.
4. "guarda su sha con git rev-parse HEAD" frente a la regla del pill "el sha de la nota si no tiene": el test no tiene nota. No se dice qué sha hace de nota.
5. Validation incluye `test_kimun_plugin_suite.py`, pero el pill de pruebas por nivel dice: "La micro corre solo su test; la suite completa corre una vez al cerrar la fase". Tampoco se indica si el primer comando debe llevar `PYTHONHASHSEED=0`.

## DRY-RUN

Hipotético, sin ejecutar:

- **Lecturas:** TaskDoc, los tres pills, `tests/test_plugin.py` (helpers, test M1e como modelo, test M1c para el detalle del finding).
- **Cambios previstos:** un solo test nuevo en `tests/test_plugin.py`.
- **Recorrido:** crear el proyecto temporal con `blog/views.py` y el `domain.clj`; commit y sha. Para `op-ok`: `declare anchors --since`, `verified-at`, commit, `next --advance --event implement`, `doctor` sin violación. Para `op-bad`: lo mismo, pero `doctor` muestra `AnchorVerifiedIsProven`, así que se aplica `reopen`.
- **Aserciones:** `next op-ok` da `specir.onto/implementado`; `next op-bad` da `specir.onto/por-implementar`.
- **Dependencias:** binario de kimun en `/home/jp/proyectos/kimun/bin/kimun`, git, pytest con el Python de anaconda.
- **Validaciones futuras:** los dos comandos del TaskDoc, sujetos a la ambigüedad 5.

## FUTURO

- El código de deskops que envía la nota está fuera de alcance; lo produce otro nodo.
- La guarda SHACL pedida a kimun (nota 20261217-204624) reemplazará los pasos 3 y 4 del pill cuando exista. Lo decide kimun.
- Un humano debe decidir qué sha usar en `verified-at` (ambigüedad 3) y si la suite completa corre en la micro o solo al cerrar la fase (ambigüedad 5).
