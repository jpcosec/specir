## REFORMULACION
- **Propósito:** que specIR escriba y compare direcciones canónicas `st/Modelo/nombre`, armadas con `sldb.api.doc_node_id(f"{modelo}:{nombre}")`, en lugar de `Modelo:nombre`, una vez que sldb acepte AD10.
- **Resultado:** las escrituras de los archivos de `files` y los tests indicados pasan en verde. El grep de `src` no encuentra escrituras armadas a mano. Las escrituras que sigan en `Modelo:nombre` se listan en el informe de cierre con la salida de sldb que lo justifica.
- **Repo:** specir. Es un `task.code` ejecutable, no un agregado.
- **Límites:** precondición AD10 en sldb main. Fuera: kimun-plugin-specir. Las lecturas siguen por `normalize_address`.

## AMBIGUEDADES
1. "Lugares de escritura que 7cef6bd8 devolvió a Modelo:nombre, uno por línea": el contenido de 7cef6bd8 no está en el input. Obligaría a inventar la lista exacta de escrituras.
2. "solo si sldb ya los devuelve canónicos" y "primero mirar con sldb qué devuelve hoy": no dicen cómo consultar sldb ni qué comando usar. Obligaría a inventar el procedimiento de comprobación.
3. "Si la suite completa muestra otro test así, entra también": "así" no tiene criterio operativo. Obligaría a decidir qué patrón cuenta.
4. "git -C /home/jp/wt/sldb-main log origin/main": la ruta no coincide con el directorio de trabajo y no se indica si hace falta `fetch`. Obligaría a suponer el estado remoto.
5. "solo encuentra lecturas o llamadas a doc_node_id": el patrón de grep no distingue lectura de escritura. Obligaría a inventar una clasificación manual.
6. "Si falla en algo que devuelve sldb... esa escritura vuelve a Modelo:nombre": no aclara si se revierte la escritura o la comparación.

## DRY-RUN
- **Lecturas:** el archivo de tarea; `git log origin/main` de AD10 en `/home/jp/wt/sldb-main`; los 14 archivos de `files`; los tests indicados; la definición de `normalize_address`.
- **Cambios previstos (no ejecutados):** reemplazar `Modelo:nombre` por `doc_node_id(...)` en cada escritura; hacer que `canonical()` en `ux/graph.py` devuelva la forma canónica; cambiar `notation` en `data/views.yaml` a `st/NotationDoc/orca` y `st/NotationDoc/ifml`; ajustar las expectativas de tests que esperen el formato antiguo.
- **Dependencias:** AD10 en sldb main; `sldb.api.doc_node_id` disponible; pytest, pytest-xdist y `/usr/bin/google-chrome`.
- **Validaciones futuras:** las dos carpetas de Validation con `PYTHONHASHSEED=0`; la suite completa una vez; el `git grep` del patrón; el informe de escrituras restantes.

## FUTURO
- Confirmar si AD10 ya está en sldb main. Mientras no lo esté, la tarea sigue en draft. Lo decide un humano o un nodo que consulte el remoto.
- Obtener la lista de escrituras de 7cef6bd8 y la respuesta de sldb sobre export ids y subjects. Lo hace otro nodo o una persona con acceso a sldb.
- Aprobar como excepción cualquier escritura que quede en `Modelo:nombre`.
- Actualizar `status` y `current_node`, que hoy son `draft` y `ritual-execution` sin historial.
