## REFORMULACION

- **Propósito:** Impedir que un elemento quede en estado *implementado* sin comprobación. Ese estado debe cumplir la forma de verificarse que declara su clase, y la comprobación se hace con formas SHACL.
- **Resultado:** Una forma SHACL por cada forma de verificarse, con severidad Violation, aplicada a los elementos implementados. Un test muestra, para cada forma, un elemento que cumple y otro que viola. Al cerrar hay un commit en `kimun-plugin-specir:<sha>`, el archivo `tests/test_kimun_plugin_suite.py` como evidencia y una materialización hacia el archivo de test del plugin.
- **Repo:** specir (`packages/specir/onto`) y kimun-plugin-specir (tests del plugin).
- **Límites:** No incluye correr las pruebas de deskops ni recibir su aviso (M6). Depende de M1b, M1d y M1e.

## AMBIGUEDADES

1. "Para las demás, lo que diga la tabla." No se incluye el contenido de `docs/modelo/deskops.md`. Un ejecutor tendría que inventar las formas de verificarse que la tabla declara.
2. "una evidencia de prueba que pasó (clase Evidence de M1d)". La forma de la clase `Evidence` no aparece en el input. Habría que inventar sus propiedades.
3. "un implemented-by, un verified-at". No se definen los nombres ni la forma de estas propiedades. Habría que inventarlas.
4. "Una clase sin forma declarada también viola." No se indica si aplica a toda clase o solo a las que tienen elementos implementados. Habría que elegir el alcance.
5. "Fuera: correr las pruebas" frente a "Validation: cd ../../kimun-plugins/... pytest". El alcance excluye correr pruebas, pero la validación las exige. Habría que decidir cuál prevalece.
6. "una materialización hacia el archivo de test del plugin". El input cita `tests/test_plugin.py` y `tests/test_kimun_plugin_suite.py` sin decir cuál es el archivo de destino.
7. "parar y decirlo en la tarea". No se indica en qué campo o sección de la tarea debe registrarse el bloqueo.

## DRY-RUN

Así lo ejecutaría un ejecutor futuro, sin ejecutar nada aquí:

- **Lecturas:** `docs/modelo/deskops.md` (tabla de formas de verificarse), `desk/drawer/plans/modelo-coherente/README.md`, `packages/specir/onto` y los tests del plugin.
- **Cambios previstos:** En `packages/specir/onto`, una forma SHACL por forma de verificarse, con `sh:severity sh:Violation`, dirigida a elementos con estado implementado. Para los elementos anclados se exige `implemented-by`, `verified-at` y evidencia de prueba aprobada. En el plugin, un test con un elemento que cumple y otro que viola por cada forma.
- **Dependencias:** M1b (la tabla aceptada), M1d (clase `Evidence`), M1e (anclaje al docstring).
- **Validaciones futuras:** `pytest tests/test_plugin.py` con `KIMUN_BIN`, `kimun pkg check --lean` y `PYTHONHASHSEED=0 pytest tests/test_kimun_plugin_suite.py`.

## FUTURO

- Un humano debe aceptar la tabla de deskops, que es la base de las formas SHACL.
- Un nodo posterior debe decidir cuándo se cierra la tarea y crear el commit con su sha.
- El aviso de deskops corresponde a M6, fuera de este encargo.
- Un humano debe decidir qué hacer con las formas que SHACL no pueda expresar, si aparecen.
