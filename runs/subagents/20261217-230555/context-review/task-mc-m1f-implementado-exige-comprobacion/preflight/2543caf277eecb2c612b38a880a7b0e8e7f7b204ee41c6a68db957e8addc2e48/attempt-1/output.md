## REFORMULACION

- **Propósito:** que un elemento del spec solo pueda quedar "implementado" si cumple la forma de verificación que declara su clase.
- **Resultado:** en kimun-plugin-specir (rama mc-m1): cuatro clases marcadoras (AnchorVerified, RuleVerified, PartsVerified, PersonVerified) como subclases de SpecElement; tres relaciones (has-part, checked-by-rule, accepted-by-person); cuatro formas SHACL con severidad Violation más ImplementedElementHasAForm; registro en pkg.edn; un test nuevo en tests/test_plugin.py con elementos que cumplen y violan, y una clase inventada en el proyecto de prueba.
- **Repo:** ../../kimun-plugins/kimun-plugin-specir, edición directa. tests/test_kimun_plugin_suite.py solo se ejecuta.
- **Límites:** no ejecutar pruebas del sistema (M6), no recibir el aviso de deskops (M6), no crear clases de M3, no programar el vencimiento de la aceptación.

## AMBIGUEDADES

1. "según esta tabla (la de M1b)": la asignación clase→forma no está en el input. Obligaría a leer la tarea M1b para saber qué clase recibe qué forma.
2. "con _declared_workspace y _shape_findings como el de M1c": el test de M1c no está en el input. Obligaría a inventar cómo se construyen los elementos que cumplen y los que violan.
3. "ElementIsNotImplemented es una forma con nombre": no dice cómo declarar ni referenciar una forma con nombre dentro de sh/or en pySHACL. Obligaría a inventar la sintaxis.
4. "La aceptación vence igual que un ancla ... no se programa acá": no queda claro si el test o la validación cubren ese vencimiento. "Done When" no lo menciona.
5. "ya en la rama mc-m1 del plugin": no indica si el ejecutor debe crear, cambiar o verificar la rama.
6. "python3 scripts/refresh_manifests.py" y el tercer comando de Validation: no indican desde qué directorio correrlos.
7. Guardrail "sin mocks ni datos fabricados": el test usa elementos y una clase inventados. El input no dice si esos fixtures son aceptables.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** onto.clj, pkg.edn, tests/test_plugin.py, desk/drawer/plans/modelo-coherente/decisiones.md, la tarea M1b (tabla) y el test de M1c.
- **Cambios previstos:**
  - onto.clj: cuatro marcadoras, asignación con rdfs/subClassOf según la tabla, tres relaciones, cuatro formas SHACL más ImplementedElementHasAForm, con restricciones dentro de sh/property.
  - pkg.edn: añadir las formas a :provides :shapes y regenerar con refresh_manifests.py.
  - test_plugin.py: un test nuevo con cuatro pares cumple/viola y la clase Inventada con sus dos hechos.
- **Dependencias:** M1b a M1e completadas; binario kimun en /home/jp/proyectos/kimun/bin/kimun.
- **Validaciones futuras:** pytest de tests/test_plugin.py con KIMUN_BIN; kimun pkg check --lean con KIMUN_NO_RESIDENT=1; PYTHONHASHSEED=0 pytest de tests/test_kimun_plugin_suite.py (solo corre).

## FUTURO

- Decidir si el vencimiento de la aceptación entra en esta tarea o en otra.
- Confirmar que la tabla de M1b es la fuente final de la asignación.
- Decidir si los fixtures construidos son compatibles con la guardrail de datos fabricados.
- Pruebas del sistema, aviso de deskops y clases de M3: tareas separadas (M6 y M3).
- Aprobar el cierre de la rama mc-m1 tras la validación.
