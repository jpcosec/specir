- **Conclusión**: El task es autocontenido pero requiere acceso a repositorios externos (`kimun-plugin-specir`, `sldb/repos`) no presentes en el directorio actual. El preflight debe validar existencia de archivos y sintaxis antes de cualquier ejecución.

- **Ambigüedades detectadas**:
    - "kimun-plugin-specir" se refiere a `../../kimun-plugins/kimun-plugin-specir`; se debe confirmar si este path es absoluto o relativo al ejecutor.
    - Se menciona `vocab.dcterms` y `prov/wasRevisionOf` como "ya existentes"; no hay contexto en el task sobre su definición en `onto.clj`, lo que implica asunción de estado externo.
    - "Un comando (def-command specir migrations ...)" copia de `capabilities`; no se especifica qué módulos exactos de `kimun` se importan en el nuevo comando, creando riesgo de duplicación de lógica.
    - "El test nuevo usa _declared_workspace, _ok y _shape_findings, que ya existen"; se asume que estos helpers son estables y accesibles desde el nuevo test sin importar `test_plugin.py` directamente.

- **DRY-RUN (Sin ejecutar)**:
    - Validar existencia de `../../kimun-plugins/kimun-plugin-specir` y `../../kimun-plugins/kimun-plugin-specir/packages/specir/onto/pkg.edn`.
    - Verificar que `vocab.dcterms` esté en `:requires` de `pkg.edn` sin modificar el archivo en esta etapa.
    - Simular la estructura del nuevo comando en `cli.clj` usando `def-command` y validar que la consulta d-q propuesta es sintácticamente válida en el lenguaje de consultas de kimun.
    - Confirmar que `retirement-reason {:kind :property}` es un patrón válido según la schema de kimun.
    - Listar los cambios esperados en `tests/test_plugin.py` y `test_kimun_plugin_suite.py` sin crearlos.
