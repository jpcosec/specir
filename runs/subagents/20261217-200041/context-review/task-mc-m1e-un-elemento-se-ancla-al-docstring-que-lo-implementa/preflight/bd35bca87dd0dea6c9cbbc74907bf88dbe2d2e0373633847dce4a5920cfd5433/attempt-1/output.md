REFORMULACION
Propósito: Definir y verificar la regla de anclaje donde el spec se vincula al docstring que implementa un elemento. El código cambia lo que dice de sí mismo si el docstring varía.
Resultado: Identificar qué elementos del spec están anclados y cuáles perdieron verificación.
Repo: `kimun-plugin-specir` (subdir `../../kimun-plugins/kimun-plugin-specir`).
Límites: Solo se tocan `onto.clj`, `tests/test_plugin.py` y `README.md`. No se modifica `spec-status` ni se crea comando CLI nuevo. Se asume existencia de `kimun` binario en `/home/jp/proyectos/kimun/bin/kimun` y funciones `at`, `_declared_workspace`, `_commit`.

AMBIGUEDADES
1. "En onto.clj, dos relaciones: implemented-by... y verified-at...". Cita: "Acá verified-at se declara a mano". Obligación a inventar: La estructura exacta de datos en `onto.clj` o cómo se serializan estas relaciones. Sin la estructura existente, no se sabe qué agregar.
2. "El ancla se escribe (s/implemented-by op-publish (at "blog/views.py" {:docstring "PostViewSet.publish"}))". Cita: "at es una función de kimun que ya existe". Obligación a inventar: La firma exacta de `at` y su namespace. El input asume conocimiento de la API de `kimun` que no está en el texto.
3. "kimun declare anchors --since SHA --format json". Cita: "kimun declare anchors". Obligación a inventar: La sintaxis exacta del CLI de `kimun` y su salida JSON. Si el comando varía, la validación falla.
4. "tests/test_plugin.py... crea con _declared_workspace... guarda con _commit, que ya existe". Cita: "que ya existe". Obligación a inventar: La implementación de estos helpers. El input asume un entorno de prueba preconfigurado en el repositorio destino.

DRY-RUN
Un ejecutor hipotético:
1. Navega a `../../kimun-plugins/kimun-plugin-specir`.
2. Modifica `onto.clj` para incluir las relaciones `implemented-by` (tipo `:object`) y `verified-at` (tipo `:property`) según la descripción. Requiere conocer el formato de `onto.clj` (ambigüedad 1).
3. Actualiza `tests/test_plugin.py` para usar `at`, `_declared_workspace`, `_commit` y simular los tres cambios (cuerpo, docstring, renombrado), verificando los estados `anchored`, `mutated`, `missing`. Requiere saber cómo funcionan los helpers (ambigüedad 4).
4. Actualiza `README.md` para documentar el comando `kimun declare anchors` y la regla de estado. Requiere saber la sintaxis CLI exacta (ambigüedad 3).
5. Ejecuta `python3 scripts/refresh_manifests.py`.
6. Valida con los tres comandos de la sección Validation.

FUTURO
El nodo decide el humano o produce el resultado si las ambigüedades sobre la API de `kimun` y la estructura de `onto.clj` se resuelven consultando código fuente local. El cierre depende de un commit en `kimun-plugin-specir` y un `deskops add materialization`.
