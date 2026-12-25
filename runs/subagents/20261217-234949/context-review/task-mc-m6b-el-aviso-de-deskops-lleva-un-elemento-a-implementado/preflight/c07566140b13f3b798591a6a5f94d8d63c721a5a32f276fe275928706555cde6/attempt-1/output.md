## REFORMULACION

- **Propósito:** probar que una nota de deskops que indica implementación de un elemento lleva ese elemento a `implementado` en kimun si cumple, y lo deja en `por-implementar` si no cumple.
- **Resultado:** un test nuevo, `test_a_deskops_notice_takes_an_element_to_implemented`, en `tests/test_plugin.py`, que recorre el camino completo con los dos casos (op-ok y op-bad).
- **Repo:** `kimun-plugin-specir`, ubicado en `../../kimun-plugins/kimun-plugin-specir` desde la raíz de specIR.
- **Límites:** no se edita el código de deskops, ni la guarda SHACL pedida a kimun, ni `tests/test_kimun_plugin_suite.py`, que solo se ejecuta.

## AMBIGUEDADES

1. **Formato de la nota:** "una nota implementa: <id>" deja `<id>` sin valor. El test no manda ninguna nota real, así que el id y el contenido de la nota hay que inferirlos.
2. **Sintaxis de Evidence:** "ev-1 es una Evidence" no define sus campos. La remisión a "los tests de M1c a M1e" obliga a copiar una sintaxis que no figura en el input.
3. **Formato de verified-at:** "escribir verified-at con el sha en el domain.clj" no indica la forma exacta del bloque.
4. **Forma de ApiOperation:** "dos ApiOperation por-implementar con origen 'declarado'" no especifica la sintaxis completa de la declaración.
5. **Alcance del reopen:** "si hay un shapes/Violation con doc igual al id" no aclara si se aplica solo a op-bad o también a op-ok.
6. **Salida de `kimun next`:** "da state specir.onto/implementado" no define cómo se extrae el estado de la salida.

## DRY-RUN

- **Lecturas previstas:** `tests/test_plugin.py` (helpers `_declared_workspace`, `_commit`, `_ok`, `_shape_findings` y los tests M1c a M1e como modelo).
- **Cambios previstos:** un proyecto temporal con `blog/views.py` (clase `PostViewSet`, métodos `publish` y `archive`), dos ApiOperation, un commit cuyo sha sirve de nota, `kimun declare anchors --since <sha>`, `verified-at` con ese sha, `next --advance --event implement`, revisión de findings y, para op-bad, `--event reopen` si hay violación.
- **Dependencias:** binario de kimun en `KIMUN_BIN`, git, pytest y el paquete specir.
- **Validaciones futuras:** los dos comandos de la sección Validation de la tarea, con `KIMUN_NO_RESIDENT=1`.

## FUTURO

- Un humano debe decidir si el contrato de la nota de deskops queda fijado y cuál es su id definitivo.
- Un humano o un nodo de planificación debe confirmar la ruta relativa de `cd` desde la raíz de specIR.
- Otro nodo debe escribir el test siguiendo la sintaxis de M1c a M1e, una vez resueltas las ambigüedades 1 a 6.
