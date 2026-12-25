### Conclusión
El task document es incompleto y funcionalmente inseguro para ejecución directa. Falta la validación de que el estado inicial `por-implementar` existe en el entorno actual y no hay garantía de que las rutas de archivos coincidan con la estructura del repositorio real.

### Ambigüedades y Riesgos (con citas textuales)

*   **Dependencia implícita de estructura de repositorio:**
    *   *Cita:* "Todo va al final de packages/specir/onto/src/specir/onto.clj"
    *   *Riesgo:* Asume una estructura de directorio fija que puede variar o ser incorrecta en el entorno local actual.
*   **Dependencia de estado preexistente en dependencias:**
    *   *Cita:* "compila y da lo que dice Done When... Probado en un proyecto temporal el 2026-12-17"
    *   *Riesgo:* No verifica si `specir.onto` ya contiene `SpecElement`, `spec-status`, o las namespaces `skos`/`scxml` requeridas por las nuevas definiciones.
*   **Mecanismo de prueba dependiente de herramienta externa:**
    *   *Cita:* "kimun next op-ok --advance --event implement escribe el cambio en kimun/specir/onto.clj del proyecto"
    *   *Riesgo:* El test asume la disponibilidad y comportamiento específico de la CLI `kimun` para modificar archivos de proyecto, lo cual puede ser frágil o requerir configuración de entorno específica.
*   **Falta de contexto de "proyecto temporal":**
    *   *Cita:* "Probado en un proyecto temporal el 2026-12-17"
    *   *Riesgo:* No se especifica la ubicación ni la configuración de este proyecto temporal, por lo que no se puede replicar el entorno de prueba exacto.

### DRY-RUN (Plan de Acción sin Ejecución)

1.  **Validar Entorno Local:**
    *   Verificar existencia de `../../kimun-plugins/kimun-plugin-specir` relativo a `specir`.
    *   Verificar existencia de `packages/specir/onto/src/specir/onto.clj` y `pkg.edn`.
    *   Verificar existencia de `tests/test_plugin.py` y `tests/test_kimun_plugin_suite.py`.
2.  **Verificar Dependencias de Código:**
    *   Buscar en `onto.clj` actual las definiciones de `SpecElement` y `spec-status`.
    *   Verificar si `vocab.scxml` y `skos` ya están en `:require` de `onto.clj`.
    *   Verificar si `vocab/scxml "1.0.0"` ya está en `:requires` de `pkg.edn`.
3.  **Planificar Cambios (Si faltan):**
    *   Extraer definiciones de CLJ: `spec-status`, conceptos `por-implementar`/`implementado`/`retirado`, máquina de estado SCXML, validaciones SHACL.
    *   Extraer definición de test: Usar `_declared_workspace` y `_shape_findings`.
4.  **Ejecutar Pruebas (Simulado):**
    *   Ejecutar: `cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_plugin.py`
    *   Ejecutar: `cd ../../kimun-plugins/kimun-plugin-specir && KIMUN_NO_RESIDENT=1 kimun pkg check --lean`
    *   Ejecutar: `PYTHONHASHSEED=0 python -m pytest -q tests/test_kimun_plugin_suite.py`
5.  **Generar Artefactos de Cierre:**
    *   Commit en `kimun-plugin-specir`.
    *   Crear `MaterializationContractDoc` con target `kimun-plugin-specir:tests/test_plugin.py`.
