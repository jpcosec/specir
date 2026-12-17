## REFORMULACION

- **Propósito:** que la evidencia de un hecho y lo que no se sabe sean elementos del grafo con identidad propia, citables y cerrables.
- **Resultado:** en `onto.clj`, las clases `Evidence` y `Unknown` (subclases de `prov/Entity`) con las relaciones `evidenced-by`, `prov/wasDerivedFrom`, `unknown-about`, `unknown-status` (conceptos SKOS abierto/resuelto) y `resolved-by`; formas SHACL de severidad Violation; una vista `open-unknowns` en `views.clj`; pruebas en `tests/test_plugin.py`.
- **Repo:** `kimun-plugin-specir`, en `../../kimun-plugins/kimun-plugin-specir` desde la raíz de specIR, editado directamente.
- **Límites:** no depender de REA ni migrar los campos de texto existentes.

## AMBIGUEDADES

1. "Los campos salen de la tabla de docs/modelo/rea.md (la entrega M1a)": el contenido de esa tabla no está en el input. Obligaría a inventar la lista de propiedades.
2. "Fuera: depender de REA" frente a "depends_on: task-mc-m1a-…" y a "Los campos salen de … rea.md": no queda claro si la salida de M1a puede usarse como insumo. Obligaría a elegir una lectura.
3. "migrar los campos de texto evidencia y desconocidos que ya existen": el input no dice si esos campos se eliminan, se conservan o coexisten con los nuevos. Obligaría a decidir el destino de datos existentes.
4. "con los conceptos SKOS abierto y resuelto" y "prov/Entity": no hay esquema SKOS ni namespace `prov` indicados. Obligaría a inventar IRIs.
5. "con el mismo tipo de declaración que piece-deps": `piece-deps` no está definido en el input. Obligaría a adivinar la forma de la declaración.
6. "Formas SHACL de severidad Violation" y "shapes/Violation en kimun doctor": no indica dónde van las shapes ni cómo las muestra `kimun doctor`. Obligaría a inventar ubicación y formato.
7. "Todo el código va en el repo … que es de specIR y se edita directo" frente al pill "los cambios en otros repos se piden por su desk": el input afirma edición directa, pero si el repo se considera otro, el ejecutor no puede editarlo. Obligaría a decidir la autorización.
8. "cd ../../kimun-plugins/kimun-plugin-specir" en Validation frente a "tests/test_kimun_plugin_suite.py" sin cd: no queda claro desde qué directorio corre la tercera validación. Obligaría a elegir el cwd.

## DRY-RUN (hipotético, sin ejecutar nada)

- **Lecturas:** `docs/modelo/rea.md` (campos de M1a), `packages/specir/onto/onto.clj`, `packages/specir/views/views.clj` (patrón `piece-deps`), `tests/test_plugin.py`, `tests/test_kimun_plugin_suite.py`.
- **Cambios previstos:** en `onto.clj`, añadir las dos clases, las cinco propiedades y los conceptos SKOS; en las shapes, dos formas Violation; en `views.clj`, la vista `open-unknowns`; en `test_plugin.py`, casos de abrir, resolver y violación.
- **Dependencias:** campos de M1a y estado de elemento de M1c.
- **Validaciones futuras:** los tres comandos de Validation; después, commit y MaterializationContractDoc.

## FUTURO

- El sha del commit y su cita `kimun-plugin-specir:<sha>` en `references`: los produce el ejecutor al cerrar.
- El MaterializationContractDoc con `target_identity` `kimun-plugin-specir:tests/test_plugin.py`: lo produce el ejecutor al cerrar.
- Decidir el destino futuro de los campos de texto existentes: lo decide un humano, fuera de este alcance.
