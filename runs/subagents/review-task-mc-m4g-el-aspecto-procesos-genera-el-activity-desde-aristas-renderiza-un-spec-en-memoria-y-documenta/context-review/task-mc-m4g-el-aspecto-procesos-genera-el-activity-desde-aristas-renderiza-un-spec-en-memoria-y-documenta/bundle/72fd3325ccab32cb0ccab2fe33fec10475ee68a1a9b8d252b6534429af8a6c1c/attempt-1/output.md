## REFORMULACION
- **Propósito:** que specIR genere specs `activity` desde las aristas de un grafo, acepte specs en memoria en `render_to_file` y documente el id BPMN de cada paso. Así deskops puede dejar de mantener su copia.
- **Resultado:** `activity_from_edges(...) -> dict` exportado desde `specir.visual`; `render_to_file` acepta un `Mapping`; una sección que explica los ids BPMN; y tests nuevos.
- **Repo:** `specir` (directorio de trabajo `/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** no tocar deskops, la ontología del plugin ni los demás aspectos. Validación con pytest sobre tres archivos de test.

## AMBIGUEDADES
1. "render_to_file(spec, ...) acepte el spec como dict, sin YAML temporal" (Rationale) contradice "escribir el YAML en un directorio temporal dentro de la función" (Implementation, paso 2). Hay que elegir entre el objetivo y el fallback.
2. "Usar el cargador que ya existe para dicts si hay uno" no se puede verificar con el input. Además, `provenance_text(spec_path)` necesita una ruta que un dict no tiene, y el input no dice qué cabecera usar. Obliga a inventarla.
3. "Una rama por arista no terminal" (Implementation) frente a "una rama por arista" más "las aristas terminales como pasos finales" (Rationale). No dice si una arista terminal también crea una clave en el paso origen.
4. "nombre = lo que va después del último '/' del id" no define qué pasa si dos nodos comparten nombre, ni si dos aristas terminales con el mismo `relation_type` generan el mismo "fin-<relation_type>". Obliga a inventar la resolución de colisiones.
5. "Con partition, cada paso lleva esa partition" no dice el tipo de `partition` (cadena, función o mapa).
6. "Docs/ (una sección sobre ids BPMN en el doc de BPMN que ya exista; si no hay...)": el input no indica qué docs existen. Obliga a elegir la ruta final.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `render_file.py` (`render_to_file`, `_resolved_view`, `provenance_text`), `__init__.py`, `schema.py` y `load_spec` (buscar un cargador de dicts), `graph.py` (`_ncname`, `uid`). El `flujo.py` de deskops solo aparece nombrado.
- **Cambios previstos:** crear `activity_from_edges.py` con docstring de procedencia; exportarlo en `__init__.py`; ampliar `render_file.py` para aceptar `Mapping` y escribir `<id>.bpmn`; añadir la sección de ids BPMN; crear `tests/visual/test_activity_from_edges.py` con los cuatro casos.
- **Dependencias:** `sldb.api` (`load_spec`, `validate_spec`, `SpecSync`, `resolve_view`) y el renderer `bpmn`.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/visual/test_activity_from_edges.py tests/visual/test_bpmn.py tests/visual/test_render_from_view.py`. Los dos últimos archivos no figuran en `files`.

## FUTURO
- Un nodo de cierre o un humano avisa a deskops por su inbox para que borre su copia.
- El commit y la actualización del board los hace el ritual de cierre (`ritual-closeout`), después de pasar la validación.
- La ejecución efectiva corresponde a un ejecutor futuro, no a este revisor.
