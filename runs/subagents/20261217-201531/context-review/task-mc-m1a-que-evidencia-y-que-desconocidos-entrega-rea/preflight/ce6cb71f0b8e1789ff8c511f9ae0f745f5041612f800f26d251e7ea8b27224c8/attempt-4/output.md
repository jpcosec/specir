REFORMULACION
Propósito: Evaluar la viabilidad y claridad de la tarea task-mc-m1a-que-evidencia-y-que-desconocidos-entrega-rea antes de ejecutarla.
Resultado: Un documento `docs/modelo/rea.md` que mapea campos de evidencia/desconocidos de REA a términos PROV-O y decisiones de specIR.
Repo: `/home/jp/proyectos/SLDB_1/specir`.
Límites: Solo análisis estático/semántico con herramientas MCP; ejecución de REA solo si se permite en el entorno del ejecutor futuro, pero esta revisión es hipotética.

AMBIGUEDADES
1. "Con las herramientas MCP de REA... analyze_javascript_application o analyze_web_bundle". ¿Cuál herramienta específica se debe usar? El input ofrece una disyuntiva ("o") sin criterio de selección. *Inventaría:* La elección de la herramienta basándome en la extensión del fixture o en la documentación externa de REA, lo cual está fuera de alcance.
2. "Se corre sobre tests/fixtures/blog_frontend". ¿Cómo se "corre" si la fase es preflight y no se ejecuta? *Inventaría:* Los argumentos exactos o la sintaxis de invocación de la herramienta MCP si no están explícitos en la descripción de la herramienta.
3. "exportar el paquete con export_evidence_bundle hacia una carpeta temporal fuera del repo". ¿Qué sucede si la herramienta MCP no soporta exportación a ruta arbitraria? *Inventaría:* Un camino alternativo o la estructura del bundle si la herramienta falla, violando la restricción de no ejecutar ni asumir capacidades no verificadas.
4. "Se toma si sirve para una de tres cosas...". ¿Quién decide la correspondencia a PROV-O si no es obvia? *Inventaría:* La interpretación semántica de los campos de REA, lo cual requiere juicio experto no definido en el input.

DRY-RUN
Lecturas: Leer `docs/modelo/rea.md` (si existe para evitar overwrite) y `tests/fixtures/blog_frontend` para inspección manual de estructura.
Cambios previstos:
1. Determinar (hipotéticamente) qué herramienta MCP aplica al fixture.
2. Simular la salida de `analyze_...` y `record_unknown`.
3. Simular la salida de `list_unknowns` y `export_evidence_bundle`.
4. Generar una tabla en `docs/modelo/rea.md` con columnas: Campo REA, Significado, Correspondencia PROV-O, Decisión specIR (Tomar/Descartar + Motivo).
Dependencias: Capacidad hipotética de las herramientas MCP para analizar JS/WASM y exportar bundles.
Validaciones futuras: Verificar que `docs/modelo/rea.md` contenga al menos un caso de evidencia y uno de desconocido con la tabla completa. Si la simulación falla, guardar error y preguntar a JP (hipotéticamente).

FUTURO
El ejecutor futuro decidirá la herramienta MCP exacta basada en la disponibilidad real y la compatibilidad con `blog_frontend`. Un humano (JP) validará las correspondencias semánticas a PROV-O y las decisiones de descarte. El resultado final se integrará en el modelo coherente specIR.
