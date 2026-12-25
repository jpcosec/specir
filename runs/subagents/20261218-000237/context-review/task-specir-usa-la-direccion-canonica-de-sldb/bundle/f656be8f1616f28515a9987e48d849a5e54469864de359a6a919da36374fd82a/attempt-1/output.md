REFORMULACION
- Propósito: que specIR siga funcionando cuando sldb 0.1.17 escriba solo la dirección canónica `st/Modelo/nombre` (AD08/AD09) y ningún documento de specIR se escriba con la forma vieja `Modelo:nombre`.
- Resultado: `src/specir`, sus datos instalados (`src/specir/data`, spec de ejemplo en `specir/`), `skills/use-specir`, los tests que comparan direcciones, y la función `element` de `packages/specir/readers` en `kimun-plugin-specir`. Se usan funciones de `sldb.api` (`format_address`, `parse_address`, `normalize_address`, `resolve_address`) en vez de armar cadenas a mano.
- Repo: specir (raíz), con dependencia de `../../kimun-plugins/kimun-plugin-specir`.
- Límites: no se tocan las otras tres escrituras viejas (`sldb://`, `docs/`, `st.{}`), no se reescriben `source_id`/`target_id` de RelationDocs existentes en un store (lo hace un comando de sldb), no se mudan documentos de otros repos, no se agrega nada nuevo a sldb. `_declaration_for` (referencia Python `modulo:Clase`) queda intacto. La materialización de cierre se crea aparte con deskops.

AMBIGUEDADES
1. "Un argumento que escribe una persona (por ejemplo el filtro view de ux/dictionary.py) se sigue aceptando en la forma que acepte sldb." No dice qué forma acepta sldb para ese argumento; obligaría a inventar si el filtro debe aceptar solo canónica, solo vieja o ambas.
2. "sldb ya acepta source_id y target_id canónicos, con la forma [store:]st/Modelo/nombre y opcionalmente /campo, #seccion o @campo al final." El paso 5 pide que `element` descarte esos sufijos, pero no dice cómo tratar un `#seccion` o `@campo` que pudiera ser el nombre real de un documento; obligaría a inventar la regla de desambiguación.
3. "Las otras tres escrituras viejas, que quedan fuera, son las que sldb nombra en su nota AD08." El input no lista esas notas dentro del encargo; no se puede verificar que `sldb://`, `docs/` y `st.{}` sean exactamente las tres sin consultar la nota de sldb.
4. "Medido el 2026-12-17 ... 22 líneas en src, 271 en tests" y "Comportamiento comprobado el 2026-12-17" aparecen como hechos, pero el DRY-RUN depende de que el sldb instalado (worktree `/home/jp/wt/sldb-main`, 0.1.17) sea el que usa la validación; el input no confirma cuál intérprete o venv corre los tests.

FUTURO
- Decidir si la suite completa se corre en robocop2 o en esta máquina (decisión de JP, ya indicada como "si está lento, acá").
- Crear la MaterializationDoc de cierre con `deskops add materialization` (paso 8), tarea humana/deskops.
- Mover de estado la tarea (`status: draft`, `current_node: ritual-execution`) tras el cierre.
- Confirmar con sldb el comando que reescribe los RelationDocs existentes (paso 6).

DRY-RUN
- Lecturas: `desk/tasks/...` (TaskDoc), rituales `execution`, `testing`, `closeout`, pills `guardrail-primero-el-estandar` y `guardrail-pruebas-por-nivel`, y los 13 archivos de `files:` más `kimun-plugin-specir:tests/test_plugin.py`.
- Cambios previstos (hipotéticos): (1) correr la suite de Validation sobre sldb 0.1.17 y guardar `runs/repro/ad08-antes.log`; (2) sustituir `f"{modelo}:{nombre}"` y prefijos `startswith("Modelo:")` por `sldb.api` en los módulos listados, excepto `_declaration_for`; (3) actualizar datos y tests; (4) en `readers.clj`, `element` quita `store:`, `st/Modelo/` y el sufijo `/campo`, `#seccion`, `@campo`, y se agrega una relación canónica a `test_plugin.py` seguida de `refresh_manifests.py`.
- Dependencias: sldb 0.1.17 (worktree), `kimun` binario en `/home/jp/proyectos/kimun/bin/kimun`, Chrome en `/usr/bin/google-chrome`, deskops para la materialización.
- Validaciones futuras (sin ejecutar): los dos comandos pytest de Validation y la suite completa con `-n 8`; greps de "Done When" sobre `src` deben no hallar `[A-Z][A-Za-z]+Doc:[a-z{]` ni `f"{...}:{...}"`.
