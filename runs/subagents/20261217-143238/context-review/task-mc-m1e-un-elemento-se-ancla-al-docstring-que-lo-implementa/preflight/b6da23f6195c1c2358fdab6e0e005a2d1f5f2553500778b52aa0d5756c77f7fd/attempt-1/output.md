REFORMULACION
- Propósito: lograr que un elemento del spec quede anclado al docstring de la implementación que lo describe, de modo que un cambio en ese docstring obligue a revisar la verificación.
- Resultado: declarar `implemented-by` (elemento → `at "ruta.py" {:docstring "Clase.metodo"}`) y `verified-at` (elemento → commit de comprobación); el estado verificado se deriva de que todas las anclas estén `anchored` desde `verified-at`, según `kimun declare anchors --since <commit>` (`anchored`, `mutated`, `missing`). Añadir al fixture `blog-store` un `views.py` mínimo con `PostViewSet.publish` y su docstring.
- Repo: `specir` (cwd), con trabajo en `packages/specir/onto`, tests y fixture del plugin `kimun-plugin-specir` (fuera del repo, en `../../kimun-plugins/`).
- Límites: no cambiar el estado solo porque el ancla cambió; no rastrear funciones renombradas; no escribir scripts que sustituyan comandos de kimun; no escribir archivos en el test de "Done When".

AMBIGUEDADES
1. "Si un comando del plugin no puede llamar a la lectura de anclas, no rodearlo con un script: dejar el comando de kimun documentado en el README del plugin y pedirlo por el inbox de kimun." No indica qué hacer si el bloqueo ocurre antes de cerrar, ni si la tarea queda parcial. Obligaría a inventar el criterio de cierre parcial.
2. "Done When: ... una materialización hacia el archivo de test del plugin." No dice qué archivo concreto ni qué contenido materializar; "tests/test_kimun_plugin_suite.py como evidencia" y "archivo de test del plugin" podrían ser el mismo o distintos.
3. "en ninguno de los casos se escribe un archivo" (Done When) convive con "Al cerrar: commit en el plugin". No aclara si el commit del plugin cuenta como escritura o si la restricción aplica solo al test temporal.
4. "Un elemento está verificado si todas sus anclas están anchored desde su verified-at." No define si `verified-at` debe ser un commit anterior o igual al `--since`, ni qué pasa si un ancla es `missing`, obligando a inventar la semántica de `missing` frente a `anchored`.
5. "Fuera: cambiar el estado solo porque el ancla cambió" no especifica qué estado se mantiene ni quién lo cambia después, lo que deja abierto qué transición es válida.
6. Los comandos de Validation usan `KIMUN_BIN=/home/jp/...` y `KIMUN_NO_RESIDENT=1` sin indicar si se espera que existan en el entorno del ejecutor; no está claro si el ejecutor debe verificarlos antes.

DRY-RUN (hipotético, nada ejecutado)
- Lecturas: `packages/specir/onto`, `tests/test_plugin.py`, `tests/test_kimun_plugin_suite.py`, README del plugin, fixture `blog-store`, `docs/modelo/deskops.md`.
- Cambios previstos: declarar `implemented-by` y `verified-at` en `onto`; añadir `views.py` mínimo al fixture; documentar en el README del plugin el comando `kimun declare anchors --since`; test temporal con repo git que cubra cambio de cuerpo, cambio de docstring y renombrado.
- Dependencias: `task-mc-m1d-evidencia-y-desconocidos-como-elementos-propios`; binario de kimun en la ruta indicada; capacidad de `kimun declare anchors` para leer anclas.
- Validaciones futuras: los tres comandos de Validation; el test temporal de Done When; commit en el plugin con referencia `kimun-plugin-specir:<sha>`.

FUTURO
- Un nodo ejecutor debe decidir si el comando de lectura de anclas funciona; si no, un humano debe abrir la petición en el inbox de kimun.
- Un humano debe resolver las ambigüedades 1–3 antes de cerrar la tarea.
- El estado final de la tarea (`draft` → cerrado) lo decide el responsable del encargo.
