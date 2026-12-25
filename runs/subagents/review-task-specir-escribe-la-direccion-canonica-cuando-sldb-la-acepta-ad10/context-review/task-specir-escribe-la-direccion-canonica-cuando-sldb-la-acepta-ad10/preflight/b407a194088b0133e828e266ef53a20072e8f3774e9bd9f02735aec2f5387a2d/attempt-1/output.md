## REFORMULACION
- **Propósito:** que specIR escriba y compare direcciones de documento en forma canónica (`st/Modelo/nombre`), armada con `sldb.api.doc_node_id(f"{modelo}:{nombre}")`, una vez que AD10 esté en sldb main.
- **Resultado:** escrituras de `src/specir` migradas, `data/views.yaml` revisado y tests que esperan `Modelo:nombre` ajustados. Las lecturas siguen por `normalize_address`.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`), con sldb como origen de AD10.
- **Límites:** fuera `kimun-plugin-specir`. No empieza antes de AD10 en main.

## AMBIGUEDADES
1. "Empieza cuando AD10 esté en sldb main": no dice qué hacer si AD10 sigue solo en `ad10-canonical-doc-refs`. Obligaría a decidir si esperar o avanzar.
2. "src/specir (extract/*, install.py, impact.py, mcp_extension.py, ux/*, visual/projections.py)" frente a `files:` (solo tres archivos): obligaría a elegir cuál lista es el alcance.
3. "los lugares que 7cef6bd8 devolvió a Modelo:nombre: su mensaje de commit y el informe ... los listan": esa lista no está en el input. Obligaría a inventar los sitios de escritura.
4. "Los que comparan salidas de sldb se cambian solo si sldb ya las devuelve canónicas": no identifica qué tests comparan esas salidas.
5. "Todo lo que specIR escribe en un store": "store" no está definido.
6. Done When: `f"[A-Z][A-Za-z]+Doc:\{` busca solo el prefijo `*Doc:`, no la forma genérica `{modelo}:{nombre}`. Obligaría a inventar el criterio de búsqueda real.
7. Scope menciona "los tests que esperan Modelo:nombre", pero Validation acota a carpetas concretas. Obligaría a decidir si hay tests fuera de esas rutas.
8. `views.yaml` está en Scope pero no en Implementation Path.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** la tarea; `git -C /home/jp/wt/sldb-main log origin/main --oneline | grep -i AD10`; el mensaje de 7cef6bd8 y `runs/ensayos/addr-sonnet-informe.md`; los módulos de Scope.
- **Cambios previstos:** reemplazar cada escritura `Modelo:nombre` por `doc_node_id(f"{modelo}:{nombre}")`; pasar a `st/Modelo/nombre` los tests de escritura; revisar la salida real de sldb antes de tocar tests de comparación; ajustar `views.yaml` si aplica.
- **Dependencias:** AD10 en sldb main; sldb importable desde specir; Chrome en `/usr/bin/google-chrome` para la suite completa.
- **Validaciones futuras:** los dos `pytest` de la tarea con `PYTHONHASHSEED=0`, y el `git grep` de Done When, una vez resuelta la ambigüedad 6.

## FUTURO
- Un humano decide si se espera a que AD10 llegue a main o se avanza en rama.
- Un humano fija la lista definitiva de alcance y el criterio de búsqueda.
- Un nodo ejecutor produce el inventario de sitios de escritura y aplica los cambios.
