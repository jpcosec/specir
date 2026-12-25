## REFORMULACION
- **Propósito:** comprobar que una nota de deskops que implementa un elemento lo lleva a `implementado` si cumple, y lo deja en `por-implementar` si no cumple.
- **Resultado:** un test nuevo, `test_a_deskops_notice_takes_an_element_to_implemented`, que recorre el camino desde la nota hasta el estado del elemento en kimun.
- **Repo:** `kimun-plugin-specir`, en `tests/test_plugin.py`, con la ruta `../../kimun-plugins/kimun-plugin-specir` desde la raíz de specIR.
- **Límites:** no incluye el código de deskops que envía la nota ni la guarda SHACL pedida a kimun (nota 20261217-204624). El test no envía notas.

## AMBIGUEDADES
1. "dos ApiOperation por-implementar con origen \"declarado\"": el input no dice la sintaxis de `domain.clj` para declararlas. Habría que inventarla.
2. "ev-1 es una Evidence": no se indican sus campos. Habría que inventarlos.
3. "escribir verified-at con el sha en el domain.clj": no se indica dónde ni con qué forma se escribe. Habría que inventarlo.
4. "Hace _commit y guarda su sha con git rev-parse HEAD" frente a "kimun declare anchors --since <sha>": no queda claro si `--since` usa el sha de la primera confirmación o el de la confirmación posterior a `verified-at`.
5. "si hay un shapes/Violation con doc igual al id": no se define qué campo es `doc` ni cómo se compara con el id.
6. "kimun next op-bad da specir.onto/por-implementar": no se aclara si op-bad recibe primero `--event implement` y luego `reopen`, o si solo recibe `reopen`.
7. "como en el test de M1c" y "el test de M1e": esos tests no están en el input, así que no se puede verificar su forma.
8. "tests/test_kimun_plugin_suite.py": el alcance solo menciona `tests/test_plugin.py`, pero Validation exige también la suite. No se sabe si esa suite necesita cambios.

## DRY-RUN
- **Lecturas previstas:** los helpers `_declared_workspace`, `_commit`, `_ok` y `_shape_findings` de `tests/test_plugin.py`, y el test de M1e como modelo.
- **Cambios previstos:** añadir un test en `tests/test_plugin.py` con `blog/views.py` (clase `PostViewSet`, métodos `publish` y `archive` con docstring), dos operaciones declaradas, `op-ok` con evidencia y `op-bad` sin ella. Después, los pasos del procedimiento: declarar anclas, escribir `verified-at`, confirmar, avanzar con `implement`, leer findings y reabrir si hay violación.
- **Dependencias:** binario de kimun (`KIMUN_BIN`), git y el entorno de pytest.
- **Validaciones futuras:** los dos comandos de Validation y el estado final de `op-ok` (`implementado`) y `op-bad` (`por-implementar`). Nada de esto se ejecuta ahora.

## FUTURO
- Un humano o el nodo de kimun debe fijar el formato de `domain.clj`, la forma de `Evidence` y la regla de `doc`, si no se resuelven en el input original.
- La guarda SHACL pedida a kimun (nota 20261217-204624) la decide y construye kimun, no este test.
- Decidir si se modifica `test_kimun_plugin_suite.py` o si basta con que pase sin cambios.
