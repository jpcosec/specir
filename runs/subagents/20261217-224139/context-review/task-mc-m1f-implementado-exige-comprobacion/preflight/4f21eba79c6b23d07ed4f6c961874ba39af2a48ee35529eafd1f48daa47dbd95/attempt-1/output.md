REFORMULACION
Propósito: Garantizar que un elemento con estado "implementado" cumpla la forma de verificación declarada por su clase.
Resultado: Un elemento solo es "implementado" si satisface su esquema de verificación SHACL.
Repo: kimun-plugin-specir (packages/specir/onto, tests/test_plugin.py).
Límites: Fuera de este repo: ejecutar pruebas del sistema y gestionar deskops de aviso (M6). Aquí solo se modifica el plugin. Se detiene si algo no es expresable en SHACL.

AMBIGUEDADES
1. "Una forma SHACL por forma de verificarse": Se refiere a crear múltiples grafos/queries SHACL distintos o una sola regla genérica? Cita: "Una forma SHACL por forma de verificarse". Inventaría la arquitectura exacta de la regla SHACL si se asume una implementación directa o parametrizada.
2. "Para ancla... Para persona...": ¿Es esto una única validación compuesta o reglas separadas? Cita: "Para ancla: ... Para persona: ...". Inventaría la estructura del grafo RDF o la lógica de composición de estas restricciones si no está explícito cómo se combinan.
3. "Si algo de la tabla no se puede expresar... parar": ¿Quién decide si no se puede expresar y cómo se registra el bloqueo en el código? Cita: "anotarlo con deskops edit task... y parar". Inventaría el mecanismo de reporte de bloqueo en el script de implementación.

DRY-RUN
1. Lectura: Leer tabla de "clase por clase" de docs/modelo/deskops.md y relaciones M1b, M1d, M1e, M1c.
2. Cambio: Crear en onto.clj relación verified-by-form por clase. Crear reglas SHACL en el plugin: severidad Violation, aplicable solo si spec-status=implementado. Incluir validación de anclas (implemented-by, verified-at, evidenced-by) y aceptación para personas.
3. Dependencia: Asegurar que los elementos de prueba tengan los triples necesarios.
4. Validación: Ejecutar `pytest tests/test_plugin.py`. Verificar que para cada forma de verificación, exista un elemento que cumple y otro que viola. Verificar extensibilidad (clase nueva sin tocar código existente). Ejecutar `kimun pkg check --lean`.

FUTURO
El humano (JP) o otro agente validarán si las reglas SHACL capturadas correctamente la lógica de negocio definida en la tabla. Se necesitarán decisiones posteriores sobre cómo manejar los casos que "no se pueden expresar en SHACL" (bloqueo). Los deskops de aviso se gestionan en M6.
