REFORMULACION
- Propósito: que un elemento solo pueda quedar "implementado" si cumple la forma SHACL de verificación que declara su clase (M1f de modelo-coherente).
- Resultado: en onto.clj, cuatro clases marcadoras (AnchorVerified, RuleVerified, PartsVerified, PersonVerified), tres relaciones nuevas (has-part, checked-by-rule, accepted-by-person), cuatro formas SHACL con severidad Violation más ImplementedElementHasAForm; registro en pkg.edn y refresh de manifiestos; un test nuevo en tests/test_plugin.py con dos casos por forma y una clase inventada en el proyecto de prueba.
- Repo: kimun-plugin-specir (../../kimun-plugins/kimun-plugin-specir). Editables: packages/specir/onto y tests/test_plugin.py. Solo lectura: tests/test_kimun_plugin_suite.py.
- Límites: no se ejecutan pruebas del sistema que el spec describe; no se recibe el aviso de deskops (M6); no se crean clases de M3 (Arquitectura, Estilo, ADR, Objetivo de negocio); no se edita otro repo.

AMBIGUEDADES
1. "Las restricciones van dentro de sh/property [{sh/path ...}], porque pySHACL no acepta sh/path directo en una NodeShape." No indica cómo expresar la forma de PersonVerified sobre la aceptación vencida (kimun declare anchors --since): el texto dice que "no es SHACL y no se programa acá", pero la forma exige "verified-at" sin definir si basta con la presencia del hecho.
2. "Cada forma es sh/or [ElementIsNotImplemented, <lo que exige>]" aplicado a PartsVerified: "que cada parte tenga spec-status implementado (sh/property con sh/path has-part y sh/node ...)". No queda claro si ese sh/node va dentro del sh/or o en una forma separada, lo que cambia qué se reporta como violación.
3. "Un elemento suyo, con rdf/type app.specir/Inventada, spec-status implementado y sin aceptación, da Violation de la forma de PersonVerified." El nombre del caso de prueba y la forma de la clase inventada en el proyecto de prueba (ns app.specir) no se fijan en el test; el input no dice qué archivo kimun/*.clj lo contiene más allá de domain.clj.
4. "tests/test_plugin.py, con _declared_workspace y _shape_findings como el de M1c": no se define si los dos casos por forma son proyectos separados o un solo proyecto con ambos elementos.
5. "Ambas formas de sh/or con 'al menos uno de cada uno'": no especifica si "implemented-by" y "verified-at" deben estar sobre el mismo elemento o basta que existan en el proyecto.

DRY-RUN
- Lecturas: onto.clj, pkg.edn, tests/test_plugin.py, la tabla de M1b en decisiones.md, y el estado de la rama mc-m1 con M1c, M1d, M1e.
- Cambios previstos: añadir cuatro marcadoras y sus rdfs/subClassOf según la tabla; tres relaciones; cuatro formas más ImplementedElementHasAForm; actualizar :provides :shapes en pkg.edn y regenerar con refresh_manifests.py; añadir un test con dos elementos por forma y la clase inventada.
- Dependencias: M1c, M1d y M1e deben estar integradas; el motor SHACL de kimun con su adaptador semántico (KIMUN_BIN apuntando al binario correcto).
- Validaciones futuras: pytest de test_plugin.py con KIMUN_BIN; kimun pkg check --lean sin residente; PYTHONHASHSEED=0 pytest de tests/test_kimun_plugin_suite.py.

FUTURO
- Decidir si el vencimiento de la aceptación (kimun declare anchors --since) se contempla en una tarea posterior o queda fuera de specIR.
- Coordinar con deskops el aviso sobre el estado implementado (M6), que lo produce otro nodo.
- Crear las clases de M3 en su propia tarea.
