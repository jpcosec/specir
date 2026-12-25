## REFORMULACION

- **Propósito:** llevar a specIR tres capacidades que hoy vive en deskops: generar un spec activity desde aristas (robado de `deskops/operations/flujo.py`, `_spec` y `_label`), aceptar un dict en `render_to_file`, y documentar y probar los ids BPMN por paso.
- **Resultado:** `activity_from_edges(...) -> dict` exportado en `specir.visual`; `render_to_file(spec, out, renderer)` que acepta `Mapping` y escribe `<id>.bpmn`; sección de docs sobre ids; tests nuevos.
- **Repo:** `specir`.
- **Límites:** no tocar deskops, la ontología del plugin ni otros aspectos.

## AMBIGUEDADES

1. "Usar el cargador que ya existe para dicts si hay uno … Si solo existe el de archivo, escribir el YAML en un directorio temporal". No se sabe si existe un cargador para dicts, así que la rama a seguir queda sin confirmar.
2. "en el doc de BPMN que ya exista; si no hay, en docs/modelo/procesos.md". No se indica si ese doc existe ni cuál es.
3. "nombre = lo que va después del último '/' del id". No se define qué pasa si el id no tiene "/", ni si `<paso>` en los ids BPMN es ese nombre o el id completo.
4. "Task_<paso>, Gateway_<paso>, Event_<paso>". No se dice qué tipo de paso produce cada prefijo.
5. "con attributes.manual se agrega ' (manual)'". No se sabe si basta un valor truthy o debe ser `true`. Tampoco se define el tipo de `partition`.
6. "clave 'relation_type [condición]'". No se indica qué ocurre si dos aristas de un mismo nodo producen la misma clave.
7. "Por defecto es ('fin-' + relation_type, relation_type)". Dos aristas terminales del mismo tipo colapsan en un id sin regla de desambiguación.
8. "el primer paso que no es destino de ninguna arista … en orden". No se dice si el orden es el de las aristas o el de los nodos.
9. "uid() solo agrega _2 en un choque". No se define el ámbito del contador (por diagrama o por render).
10. "renderer=None". No se indica qué renderer usar por defecto.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** la tarea; `deskops/operations/flujo.py` (`_spec`, `_label`); `graph.py` (`_ncname`, `uid`, prefijos); `render_file.py`; `load_spec` y `schema.py`; `visual/__init__.py`; `tests/visual/test_bpmn.py`.
- **Cambios previstos:** crear `activity_from_edges.py` y `test_activity_from_edges.py`; exportar en `__init__.py`; ampliar `render_file.py` con la rama `Mapping`; añadir la sección de ids en docs.
- **Dependencias:** pytest; el cargador de dict, si existe; la convención de ids de `graph.py`.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/visual/test_activity_from_edges.py tests/visual/test_bpmn.py tests/visual/test_render_from_view.py`; comprobar los exports y que el doc explique la fórmula del id.

## FUTURO

- Un ejecutor decide la rama del cargador tras leer `load_spec` y `schema.py`.
- Un humano decide el renderer por defecto y la ubicación del doc si no existe ningún doc BPMN.
- Un humano o un nodo define cómo y cuándo se avisa a deskops por inbox, y deskops borra su copia del tempfile.
