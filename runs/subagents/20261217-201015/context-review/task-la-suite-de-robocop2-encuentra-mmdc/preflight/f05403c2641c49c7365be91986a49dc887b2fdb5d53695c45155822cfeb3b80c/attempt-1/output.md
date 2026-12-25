**REFORMULACION**
- **Propósito:** que los tests de mermaid de la suite completa (T7) dejen de fallar con MermaidEngineUnavailable, porque el comando de la suite no indica dónde está `mmdc`.
- **Resultado:** la clave `integrate.suite` de `desk/config.json` define `SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc` junto a `PYTHONPATH=$PWD/src`, y los tests de Validation pasan en robocop2.
- **Repo:** `specir`, en robocop2 bajo `/mnt/ssd/proyectos/SLDB_1/specir`.
- **Límites:** no tocar `src/specir/visual/lint_mermaid.py`, no instalar nada en robocop2.

**AMBIGUEDADES**
1. "en el texto que sigue a "sh", "-c"": el input no incluye el contenido de `integrate.suite`. Obligaría a inventar la cadena exacta y a suponer que `PYTHONPATH=$PWD/src` está ahí.
2. "Esa es la ruta que el propio script indica en su comentario de uso.": el comentario no figura en el input. Obligaría a asumir que la ruta existe y es correcta en robocop2.
3. "En robocop2, en /mnt/ssd/proyectos/SLDB_1/specir": el input no dice cómo se accede a robocop2 ni si el ejecutor tiene acceso. Obligaría a inventar el medio de ejecución.
4. "La salida está en runs/repro/ui-t7-mmdc.log": el contenido no se aporta. Obligaría a dar por confirmada la cifra de fallos sin verla.
5. "31 de los 32 fallos de la suite completa (T7)": "T7" no está definido y la cifra no es verificable con el input.
6. "el comando de desk/config.json la trae": Done When no exige correr `integrate.suite`, sino pytest directo con la variable. Obligaría a decidir si el cierre requiere la suite.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** `desk/config.json` (clave `integrate.suite`); en robocop2, comprobar que existe `/mnt/ssd/herramientas/mermaid-cli/mmdc`; `runs/repro/ui-t7-mmdc.log` como referencia.
- **Cambios previstos:** una sola edición en `desk/config.json`: insertar `SPECIR_MMDC=...` tras `PYTHONPATH=$PWD/src` en la cadena de `integrate.suite`.
- **Dependencias:** acceso a robocop2, `../.venv/bin/python`, tests en `tests/visual/`.
- **Validaciones futuras:** pytest con las tres rutas indicadas y la variable; verificar por lectura que `integrate.suite` contiene `SPECIR_MMDC`. Si `mmdc` no existe en esa ruta, detenerse y reportar el bloqueo, sin mocks ni datos fabricados.

**FUTURO**
- Un humano autoriza el cambio en `desk/config.json` y el acceso a robocop2.
- Si la ruta de `mmdc` no es válida, un humano decide la ruta correcta o una instalación, que queda fuera de alcance.
- Un humano decide si el cierre exige correr `integrate.suite` completo además de pytest directo.
- Tras la validación, un humano o un nodo posterior cambia el status de la tarea.
