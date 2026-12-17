## REFORMULACION
- **Propósito:** que un elemento del spec tenga estado y que kimun conozca sus transiciones.
- **Resultado:** en `specir/onto`, la relación spec-status, un `skos/ConceptScheme` SpecStatus con tres conceptos (por-implementar, implementado, retirado) y una máquina SCXML sobre `SpecElement` (`sh/path spec-status`). Eventos: `implement`, `reopen` y `retire` (retirado es final). Una forma admite a lo más un estado del esquema. El estado se declara en `.clj`, no en el documento sldb. Los elementos extraídos del código no tienen estado.
- **Repo:** `specir` (`packages/specir/onto`) y `kimun-plugin-specir` (tests). El commit va al plugin.
- **Límites:** sin campos nuevos en los modelos Python. Quedan fuera M1f, M1e y M1g.

## AMBIGUEDADES
1. "con el mismo término que usa el lector de sldb, no en el documento de sldb": el input no dice cuál es ese término. Obligaría a inventar el nombre (¿`desk/status`?, ¿`spec-status`?).
2. "packages/specir/onto y tests del plugin": no indica en qué repo está `packages/specir/onto`. Obligaría a elegir entre el directorio de trabajo y el plugin.
3. "una materialización hacia el archivo de test del plugin": el input nombra `tests/test_plugin.py` y `tests/test_kimun_plugin_suite.py`, y no dice cuál es el destino ni qué significa "materialización". Obligaría a elegir.
4. "Un elemento extraído del código no necesita estado": no dice cómo distinguir un elemento extraído de uno declarado. Obligaría a inventar el criterio.
5. "se declara ... en estado por implementar": no dice qué estado tiene un elemento sin relación spec-status. Obligaría a inventar un valor por defecto.

## DRY-RUN
- **Lecturas:** `kimun/desk.clj` (relación `desk/status` y `desk/TaskStatus`), `specir/packages/specir/onto`, el lector de sldb para el término, y los tests del plugin.
- **Cambios previstos:** en `onto`, declarar relación, esquema, conceptos, máquina SCXML con `targetClass` y `path`, y transiciones. En tests, cubrir `kimun next`, `--advance` y el estado fuera de esquema como violación.
- **Dependencias:** `task-mc-m0-cerrar-lo-abierto` (estado no verificable desde el input), binario en `/home/jp/proyectos/kimun/bin/kimun` y entorno en `../../kimun-plugins`.
- **Validaciones futuras:** los tres comandos de Validation (pytest del plugin, `kimun pkg check --lean` y la suite con `PYTHONHASHSEED=0`), más el commit `kimun-plugin-specir:<sha>`.

## FUTURO
- Verificar si `task-mc-m0-cerrar-lo-abierto` está cerrada, ya que es dependencia declarada.
- Decidir si el cambio en el plugin se pide primero a su desk, según el guardrail de cambios en otros repos.
