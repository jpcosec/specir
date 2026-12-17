## REFORMULACION

- **Propósito:** poder declarar que un elemento del modelo está en un lugar y migrará a otro, o documentar varias versiones de una interfaz.
- **Resultado:** el spec indica qué versión está vigente, cuál viene y qué reemplaza a qué. Una migración son dos elementos: el vigente, con `dcterms/isReplacedBy` hacia el nuevo, y el nuevo, por implementar. Una vista lista las migraciones abiertas. Retirar un elemento cuyo reemplazo no está implementado es una violación.
- **Repo:** `packages/specir/onto`, `packages/specir/views` y tests del plugin `kimun-plugin-specir`.
- **Límites:** no se hace la migración del código. Depende de `task-mc-m1f-implementado-exige-comprobacion`.

## AMBIGUEDADES

1. "Los tests del plugin" y "packages/specir/onto" están en repos distintos. La cita "Al cerrar: commit en el plugin citado como kimun-plugin-specir:<sha>" no dice qué cambios van en cada repo, y el guardrail de otros repos exige pedirlo por su desk.
2. "Usar los términos ya compilados" no dice dónde están compilados ni si `prov/wasRevisionOf` e `isReplacedBy` ya existen en el onto.
3. "Una vista lista las migraciones abiertas": no se indica nombre ni ruta de la vista.
4. "Una materialización hacia el archivo de test del plugin": no se dice qué archivo. Validation cita `tests/test_plugin.py` y `tests/test_kimun_plugin_suite.py`, y el cierre cita el segundo como evidencia.
5. "cd ../../kimun-plugins/…": la base relativa no está clara. Desde `desk/tasks` apunta a `specir/kimun-plugins`; desde la raíz de trabajo apunta a `proyectos/kimun-plugins`.
6. `KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun` fija una ruta de un entorno concreto.
7. "dos versiones de una pantalla" usa "pantalla", mientras el resto habla de elementos e interfaces. Tampoco se indica el formato del campo de "por qué no hay reemplazo".
8. Nada dice dónde vive la regla de "retirar antes de implementar" (validador, onto o vista).

## DRY-RUN (no ejecutado)

- **Lecturas previstas:** `docs/modelo/README.md`, `docs/modelo/deskops.md`, el README del plan de modelo coherente, el onto de `packages/specir` y las vistas existentes.
- **Cambios previstos:** añadir o ajustar términos de versión y reemplazo en el onto; añadir una vista de migraciones abiertas; añadir tests que cubran dos versiones coexistentes, la lista de migraciones y la violación al retirar antes de implementar.
- **Dependencias:** m1f comprobado; ruta de `kimun-plugin-specir` resuelta; decisión sobre qué repo recibe cada cambio.
- **Validaciones futuras:** los tres comandos de Validation, una vez resueltas las rutas.

## FUTURO

- Un humano decide la división de cambios entre `specir` y `kimun-plugin-specir`, y pide el cambio en el repo del plugin por su desk.
- Un humano fija la base de rutas, el valor de `KIMUN_BIN` y el archivo de evidencia.
- Un nodo de ejecución crea el sha del commit y la materialización de tests tras implementar.
- Un humano confirma si "pantalla" es una vista o un elemento del onto.
