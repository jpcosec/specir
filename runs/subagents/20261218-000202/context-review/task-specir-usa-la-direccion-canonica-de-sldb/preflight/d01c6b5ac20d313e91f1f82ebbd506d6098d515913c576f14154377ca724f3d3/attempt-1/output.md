## REFORMULACION
- **Propósito:** que specIR siga funcionando con sldb 0.1.17, que escribe solo la dirección canónica `st/Modelo/nombre`, antes de que sldb integre AD09.
- **Resultado:** ningún documento de specIR se escribe con `Modelo:nombre`, y pasan los tres comandos de Validation y los greps de Done When.
- **Repo:** specIR (src/specir, datos instalados, skills/use-specir, tests) y, en `../../kimun-plugins/kimun-plugin-specir`, `element` en `readers.clj` y `tests/test_plugin.py`.
- **Límites:** no se tocan `sldb://`, `docs/` ni `st.{}`; no se mudan documentos de otros repos; no se reescriben `source_id`/`target_id` de RelationDoc ya escritos en un store.

## AMBIGUEDADES
1. Cita: "Reemplazar cada f"{modelo}:{nombre}" y cada comparación por prefijo ... por esa función." No dice qué función de sldb.api sustituye las comparaciones por prefijo. Habría que inventar cuál usar para leer el modelo.
2. Cita: "se sigue aceptando en la forma que acepte sldb." No dice qué formas acepta sldb para ese argumento. Si acepta ambas, habría que decidir cuál mantener.
3. Cita: "sldb main 94ac26165" (references) frente a "commit 7ebece743" (Implementation Path). No queda claro qué commit es la referencia para validar.
4. Cita: "skills/use-specir y los tests" (Scope). La lista de files no incluye skills, src/specir/data ni specir/. Habría que inventar qué archivos concretos entran.
5. Cita: "buscar f"{...}:{...}" con un modelo y un nombre". El patrón no está definido, y el primer grep solo cubre modelos que terminan en Doc. Habría que inventar el criterio de cierre.

## DRY-RUN
- **Lecturas:** el task; `sldb.api` en `/home/jp/wt/sldb-main`; los 11 módulos de src/specir; los tests citados; `readers.clj` y `test_plugin.py`.
- **Cambios previstos (no ejecutados):** guardar la salida de la suite previa en `runs/repro/ad08-antes.log`; reemplazar f-strings y comparaciones por prefijo en esos módulos, salvo `_declaration_for` en install.py; actualizar datos y tests; en `element`, quitar `store:`, `st/Modelo/` y el sufijo `/campo`, `#sección` o `@campo`; agregar una relación canónica en `test_plugin.py`; regenerar manifests.
- **Dependencias:** worktree de sldb 0.1.17; binario kimun en `/home/jp/proyectos/kimun/bin/kimun`; deskops para la materialización de cierre.
- **Validaciones futuras:** los tres comandos de Validation y los greps de Done When.

## FUTURO
- Un humano decide si la suite final corre en robocop2 o en esta máquina.
- Un humano decide cuándo sldb integra AD09, tras la migración de sus consumidores.
- Otro nodo o humano crea el MaterializationDoc con `deskops add materialization` al cerrar.
- sldb produce el comando que reescribe los `source_id`/`target_id` de RelationDoc en stores.
