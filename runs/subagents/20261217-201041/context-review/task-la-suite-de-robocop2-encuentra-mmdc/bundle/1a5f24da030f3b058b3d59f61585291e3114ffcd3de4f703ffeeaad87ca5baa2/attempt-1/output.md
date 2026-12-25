## REFORMULACION
- **Propósito:** que `integrate.suite` encuentre el `mmdc` de robocop2 y deje de fallar con `MermaidEngineUnavailable` (31 de 32 fallos de T7).
- **Resultado:** la línea `sh -c` de `integrate.suite` en `desk/config.json` incluye `SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc` justo después de `PYTHONPATH=$PWD/src`, y los tests visuales pasan en robocop2 con esa variable.
- **Repo:** specir, en `/mnt/ssd/proyectos/SLDB_1/specir`.
- **Límites:** solo la clave `integrate.suite`. No tocar `src/specir/visual/lint_mermaid.py` ni instalar nada en robocop2.

## AMBIGUEDADES
1. "mmdc está en robocop2, pero el comando de la suite no dice dónde." No se indica si robocop2 es un host remoto o la máquina local, ni dónde corre `integrate.suite`. Obligaría a inventar el host de ejecución.
2. "Esa es la ruta que el propio script indica en su comentario de uso." El comentario no está en el input, así que la existencia de `/mnt/ssd/herramientas/mermaid-cli/mmdc` no se puede verificar.
3. "`../.venv/bin/python`" frente a la pill: "No usar el .venv del repo: tiene un sldb viejo", y "usan el Python de anaconda y PYTHONHASHSEED=0". La Validation usa un venv que la pill prohíbe y omite `PYTHONHASHSEED=0`. Obligaría a elegir cuál seguir.
4. "Esos tests pasan en robocop2." No define si un *skip* cuenta como pasar, ni si la suite completa (`tests`) debe quedar verde o solo los tres archivos.
5. "31 de los 32 fallos de la suite completa (T7)." El log `runs/repro/ui-t7-mmdc.log` no se incluyó, así que el conteo no se puede comprobar.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** el TaskDoc y `desk/config.json` (clave `integrate.suite`). Quedan fuera del bundle el log T7, `tests/visual/*` y el ritual de testing.
- **Cambios previstos:** en el string de `integrate.suite`, insertar `SPECIR_MMDC=/mnt/ssd/herramientas/mermaid-cli/mmdc` entre `PYTHONPATH=$PWD/src` y `SPECIR_WORKSPACE=...`. Nada más.
- **Dependencias:** `mmdc` presente en robocop2; el venv en `../.venv`; la pill de pruebas por nivel y la de "sin mocks" (si falta una dependencia real, detenerse y reportar).
- **Validaciones futuras:** correr el comando de Validation en robocop2 desde `specir`, confirmar que la clave contiene la variable y cerrar según el ritual de closeout.

## FUTURO
- Un humano decide si el host de ejecución es robocop2 y si la ruta absoluta en la config compartida es aceptable o debe venir del entorno.
- El nodo de integración de fase decide si la suite completa verifica T7, según la pill de pruebas por nivel.
- La integración (commit y push por el job `integrate`) y el cierre del task son decisiones posteriores.
