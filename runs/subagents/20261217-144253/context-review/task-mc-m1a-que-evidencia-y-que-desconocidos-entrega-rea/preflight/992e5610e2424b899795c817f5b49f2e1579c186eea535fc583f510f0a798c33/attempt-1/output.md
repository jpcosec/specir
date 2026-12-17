## REFORMULACION

- **Propósito:** aprender de la salida real de REA qué campos tienen una evidencia y un desconocido, para decidir qué toma specIR. specIR no depende de REA.
- **Resultado:** `docs/modelo/rea.md` con un ejemplo real de evidencia y otro de desconocido, cada uno con la herramienta y los argumentos que lo produjeron, más una tabla por campo: significado, correspondencia en PROV-O o "sin correspondencia", y decisión de tomarlo o descartarlo con motivo.
- **Repo:** `specir` (`/home/jp/proyectos/SLDB_1/specir`), sobre `tests/fixtures/blog_frontend`.
- **Límites:** un solo documento. `runs/rea/` no se versiona. No se declaran clases en la ontología (eso es M1d).

## AMBIGUEDADES

1. "analyze_javascript_application o analyze_web_bundle": el input no dice cuál usar. Obligaría a elegir una herramienta.
2. "Registrar un desconocido con record_unknown": no indica qué desconocido registrar ni con qué argumentos.
3. "Se toma si sirve para una de tres cosas": "sirve" no tiene criterio verificable. Obligaría a juzgar caso por caso.
4. "con qué término de PROV-O corresponde": no hay mapeo de campos a términos. Obligaría a inventarlo.
5. "Si REA no puede analizar el fixture, el documento lleva el error": no dice si la tarea cierra así o queda bloqueada. Choca con la validación "tiene una evidencia y un desconocido reales".
6. "runs/rea/, que no se versiona": no dice si ya está ignorado por git ni quién crea el directorio.
7. "Con las herramientas MCP de REA": no dice si están disponibles en el entorno del ejecutor.
8. `depends_on: task-mc-m0-cerrar-lo-abierto`: no indica si esa tarea debe estar cerrada antes.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** `docs/modelo/README.md`, `desk/drawer/plans/modelo-coherente/README.md`, y el contenido de `tests/fixtures/blog_frontend`.
- **Cambios previstos:** crear `docs/modelo/rea.md` con los dos ejemplos y la tabla. La salida exportada iría a `runs/rea/`, fuera de versionado.
- **Dependencias:** herramientas MCP de REA disponibles, y la tarea m0 cerrada.
- **Validaciones futuras:** `rea.md` contiene una evidencia y un desconocido con herramienta y argumentos. La tabla cubre todos los campos de ambos. Cada campo tiene significado, correspondencia y decisión.

## FUTURO

- **Decide un humano:** si REA queda disponible para esta tarea; si un fallo del fixture cierra la tarea con error o la reintenta; si se aprueban los guardrails de las pills.
- **Otro nodo:** la ejecución de `ritual-execution` que corre REA y escribe el documento; M1d, que declara clases a partir de la tabla.
