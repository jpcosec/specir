REFORMULACION
Propósito: Ejecutar el preflight de validación para la tarea `task-mc-m1g-versiones-y-migraciones-de-un-elemento`.
Resultado: Un reporte que confirma si la implementación propuesta en `kimun-plugin-specir` cumple con los criterios de aceptación antes de proceder.
Repo: `kimun-plugin-specir` (dentro del workspace `specir`).
Límites: Solo se evalúa la corrección de los pasos de implementación y validación descritos. No se toca la migración de código real fuera de este plugin.

AMBIGUEDADES
1. "probado en un proyecto temporal...": El input afirma que ya fue probado, pero no proporciona el repositorio ni el SHA de esa prueba temporal. Obligaría a inventar el contexto de esa prueba previa para validar su éxito.
2. "commit, citado en references como repo-kimun-plugin-specir:<sha>": El campo `references` no contiene este commit SHA. Obligaría a inventar el SHA del commit de cierre esperado.
3. "MaterializationContractDoc... con target_identity kimun-plugin-specir:tests/test_plugin.py": No hay un objeto de este tipo en el input actual. Obligaría a inventar el contenido del desk operation.

DRY-RUN
Lecturas: Leer `packages/specir/onto.clj`, `packages/specir/onto/pkg.edn`, `packages/specir/cli.clj` y `tests/test_plugin.py` dentro de `kimun-plugin-specir`.
Cambios previstos: Verificar que `onto.clj` requiera `vocab.dcterms` y `pkg.edn` lo declare. Validar que las formas (IsNotRetired, etc.) estén definidas con prefijo `specir.onto/`. Verificar que `cli.clj` tenga el comando `specir migrations`.
Dependencias: Requiere que `kimun` esté instalado y accesible vía `KIMUN_BIN`.
Validaciones futuras:
1. Ejecutar `cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py`.
2. Ejecutar `cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean`.
3. Ejecutar `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`.
El ejecutor debe confirmar que los tests pasan y que la lógica de migraciones muestra correctamente las dos versiones de `InterfaceScreen`.

FUTURO
Decide un humano la aprobación final basándose en los resultados de los tests. Produce el commit en `kimun-plugin-specir` y registra el `MaterializationContractDoc` en el desk.
