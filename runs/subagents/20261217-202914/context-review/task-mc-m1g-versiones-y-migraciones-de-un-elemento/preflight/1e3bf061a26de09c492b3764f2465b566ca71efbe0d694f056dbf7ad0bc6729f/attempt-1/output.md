REFORMULACION
Propósito: Especificar el comportamiento del plugin `kimun-plugin-specir` para gestionar versiones y migraciones de elementos, definiendo reglas semánticas, ontológicas y de verificación.
Resultado: Código en `kimun-plugin-specir` que declara relaciones de migración (`isReplacedBy`, `wasRevisionOf`), formas SHACL para validar estados (no retirado, con motivo, reemplazo implementado) y un comando CLI `specir migrations` para listar migraciones pendientes.
Repo: `kimun-plugin-specir` (dentro de `specir`).
Límites: Solo implementación del plugin y sus tests. No incluye la ejecución real de la migración del código cliente.

AMBIGUEDADES
1. "La sintaxis de los pasos ya se comprobó aparte, así que se puede copiar tal cual." -> ¿Qué sintaxis exacta? No hay snippet en el input. Obligaría a inventar la estructura de los pasos SHACL o la consulta Datalog.
2. "Una migración abierta es un elemento con isReplacedBy hacia uno que está por-implementar." -> ¿El target "por-implementar" debe existir ya como elemento, o es una declaración de intención? Si no existe, ¿cómo se valida? Obligaría a inventar la lógica de existencia del target.
3. "Un comando (def-command specir migrations ...) copiado de capabilities..." -> No se provee el código de "capabilities". Obligaría a inventar la firma exacta de `def-command` y la estructura de la consulta `d-q`.
4. "python3 scripts/refresh_manifests.py" -> Ruta relativa a qué directorio? Obligaría a asumir el directorio de trabajo del ejecutor.

DRY-RUN
1. Lectura: `pkg.edn` para dependencias, `onto.clj` para ontología, `cli.clj` para comandos, `test_plugin.py` para tests.
2. Cambios previstos:
   - `onto.clj`: Agregar `:vocab.dcterms` y definir propiedades `retirement-reason`. Definir formas SHACL (`IsNotRetired`, `HasAReplacement`, etc.) usando `sh/in`, `sh/minCount`, `sh/or`.
   - `cli.clj`: Implementar `def-command specir migrations` que consulte triples con `vocab.dcterms/isReplacedBy` y estado `por-implementar`. Retornar mapa con conteo y lista de pares `{:from, :to}`.
   - `test_plugin.py`: Añadir test que cree dos `InterfaceScreen`, una migrando a otra, ejecute `specir migrations` y verifique que `kimun doctor` reporte violaciones si se retira sin razón o reemplazo no implementado.
3. Dependencias: `kimun-plugin-specir` debe estar instalado o en `:classpath`. `pytest` debe estar disponible.
4. Validaciones futuras: Ejecutar `python -m pytest -q tests/test_plugin.py` y `kimun pkg check --lean`. El resultado debe ser 0 errores.

FUTURO
Otro nodo (ej. `task-mc-m1h-ejecutar-migraciones`) decidirá cómo aplicar los cambios de esquema señalados por este plugin. Un humano validará que `kimun doctor` no reporte falsos positivos en los tests.
