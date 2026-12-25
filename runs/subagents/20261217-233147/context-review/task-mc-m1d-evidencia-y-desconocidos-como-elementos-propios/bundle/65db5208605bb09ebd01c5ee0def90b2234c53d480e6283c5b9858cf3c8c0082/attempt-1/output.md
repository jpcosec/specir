## REFORMULACION

- **Propósito:** que la evidencia y los desconocidos de specIR sean elementos con identidad en el grafo, no campos de texto. Así una evidencia puede citarse desde varios hechos y un desconocido puede cerrarse con una evidencia.
- **Resultado:** en `kimun-plugin-specir`, clases `Evidence` y `Unknown` (subclases de `prov:Entity`), relaciones `evidenced-by`, `unknown-about`, `unknown-status` y `resolved-by`, un esquema SKOS `UnknownStatus` (abierto/resuelto), dos formas SHACL y un comando `kimun specir unknowns`. Un desconocido resuelto sin `resolved-by` debe aparecer como violación en `kimun doctor`.
- **Repo:** `kimun-plugin-specir` (../../kimun-plugins/kimun-plugin-specir).
- **Límites:** no depende de REA ni migra los campos de texto existentes. Toca `packages/specir/onto`, `packages/specir/cli` y `tests/test_plugin.py`.

## AMBIGUEDADES

1. Cita: "Los campos propios de Evidence salen de la tabla de docs/modelo/rea.md (la entrega M1a); lo de abajo no depende de ella." Contradice "Fuera: depender de REA", y la tabla no está en el input. Para definir los campos de `Evidence` habría que inventarlos.
2. Cita: "El test nuevo usa _declared_workspace, _ok y _shape_findings, que ya existen". No se dice qué datos debe contener el workspace del test (qué desconocidos abiertos y resueltos). Habría que inventar el fixture.
3. Cita: "tests/test_kimun_plugin_suite.py de specIR". La validación lo ejecuta desde la raíz de specIR, pero el nombre aparece también como ruta del plugin. No queda claro dónde vive el archivo.
4. Cita: "references: repo-kimun-plugin-specir:1526a62". El SHA de cierre aún no existe; no se indica si `1526a62` es la base o debe sustituirse.
5. Cita: "python -m pytest" en Validation frente a "Los tests de Python de specIR usan el Python de anaconda". No se sabe qué intérprete usar.

## DRY-RUN

Ejecutaría, sin ejecutar: leer el TaskDoc, `onto.clj`, `pkg.edn`, `cli.clj` y `tests/test_plugin.py`, y `rea.md` solo si se resuelve la ambigüedad 1.

Cambios previstos: añadir el `:require` de `vocab.prov` y la dependencia en `pkg.edn`; declarar las clases, relaciones, el esquema SKOS y las formas; añadir el comando `unknowns` y un test; ejecutar `refresh_manifests.py`.

Validaciones futuras: los tres comandos de la sección Validation, con `KIMUN_BIN` y `PYTHONHASHSEED=0` tal como están escritos.

## FUTURO

- Decidir si `rea.md` es prerrequisito o si los campos de `Evidence` se definen aquí (ambigüedad 1).
- Decidir qué SHA se cita en `references` (ambigüedad 4).
- Un ejecutor futuro debe producir el commit y el `MaterializationContractDoc` con `target_identity kimun-plugin-specir:tests/test_plugin.py`.
- Confirmar el estado de M1a y M1c, de los que depende la tarea.
