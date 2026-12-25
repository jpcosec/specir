REFORMULACION
- Propósito: que specIR escriba, en todo store de sldb, la dirección canónica `Modelo:nombre` que sldb acepta (armada con `sldb.api.doc_node_id`), en lugar de `Modelo:nombre`, una vez que sldb liberó AD10 en su rama main.
- Resultado: cambio en los archivos listados en `files` (extractores, install, ux, impact, mcp_extension, views.yaml) más los tests que esperan la forma antigua; ambas suites pasan y las escrituras que quedan en la forma antigua se listan en el informe de cierre con la salida de sldb que lo justifica.
- Repo: specir (la tarea vive en `desk/tasks`; el sldb de referencia en `/home/jp/wt/sldb-main`).
- Límites: fuera de alcance `kimun-plugin-specir`. No se empieza si AD10 no está en `origin/main`; queda en draft. Las lecturas siguen por `normalize_address`.

AMBIGUEDADES
1. "Si la suite completa muestra otro test así, entra también": no define qué se hace si ese test está fuera de las carpetas listadas, ni si cuenta como parte del alcance para cerrar. Obligaría a inventar el criterio de inclusión.
2. "solo si sldb ya los devuelve canónicos" (impact.py, mcp_extension.py): no indica cómo se decide "ya canónico" ni qué salida de sldb sirve de prueba; el texto manda mirar con sldb, pero no fija el criterio.
3. "Si falla en algo que devuelve sldb ... se cambia solo si ya es canónico": si el hallazgo es parcialmente canónico, la regla no dice si se cambia la parte o nada.
4. "Toda escritura que siga en Modelo:nombre queda listada": el formato del informe de cierre no está definido.
5. "lo que specIR escribe en un store o compara con una salida de sldb" frente a "Por 'store' se entiende...": la definición de store se da en prosa sin delimitar si `install.py` (que solo siembra) cuenta como escritura del mismo tipo.

FUTURO
- Decidir si AD10 ya está en sldb main (la comprobación git es una acción humana o de otro nodo).
- Cerrar la rama ad10-canonical-doc-refs de sldb y su nota 20261218-000008 (decisión de sldb).
- Redactar el informe de cierre con las escrituras que quedan en Modelo:nombre.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas previstas: TaskDoc, `git log origin/main | grep AD10` en sldb, los archivos de `files`, sus tests y la salida de `sldb.api.doc_node_id` y de los hallazgos de sldb.
- Cambios previstos: sustituir cada escritura `f"{modelo}:{nombre}"` por `doc_node_id(...)` en extract/*, install.py, ux/graph.py, ux/dictionary.py, ux/matrix.py; ajustar impact.py, mcp_extension.py y views.yaml (`notation` a `st/NotationDoc/...`) solo donde sldb ya devuelve canónico; cambiar expectativas en los tests.
- Dependencias: AD10 en sldb main; kimun no participa.
- Validaciones futuras: `PYTHONHASHSEED=0 python -m pytest -q tests/extract tests/ux tests/test_install.py tests/test_mcp_extension.py tests/visual tests/models`, luego la suite completa con `-n 8`; el grep de `git grep -nE` sobre src debe encontrar solo lecturas o llamadas a `doc_node_id`.
