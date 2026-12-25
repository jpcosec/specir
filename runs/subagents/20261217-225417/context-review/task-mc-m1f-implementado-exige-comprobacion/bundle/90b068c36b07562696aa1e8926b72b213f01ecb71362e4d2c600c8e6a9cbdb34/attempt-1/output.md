**REFORMULACION**
- **Propósito:** un elemento de specIR solo puede figurar como implementado si cumple la forma de verificarse que declara su clase. La comprobación la hace el motor SHACL/OWL de kimun.
- **Resultado:** en `onto.clj`, una relación `verified-by-form` por clase. Una forma SHACL por forma de verificarse, con severidad Violation, que aplica a `spec-status` implementado. Una regla para clase implementada sin `verified-by-form`. Tests con un caso que cumple y otro que viola por forma, y una clase inventada cubierta sin tocar el paquete.
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir`), editable directamente. Archivos: `packages/specir/onto` y `tests/test_plugin.py`.
- **Límites:** no ejecutar las pruebas del sistema que describe el spec ni recibir el aviso de deskops (son M6). Sin mocks ni datos fabricados. Si algo de la tabla no se puede expresar en SHACL, anotarlo con `deskops edit task` en `summary` y parar.

**AMBIGUEDADES**
1. «la tabla clase por clase de docs/modelo/deskops.md». El documento no se incluye. Obligaría a inventar las clases, sus formas de verificarse y sus relaciones.
2. «Para ancla: al menos un implemented-by, un verified-at y un evidenced-by». No dice si el «al menos uno» aplica a todas las clases de ancla. Obligaría a elegir la cardinalidad por clase.
3. «Para persona: quién y cuándo aceptó». No nombra los predicados de la aceptación. Obligaría a inventarlos.
4. «si kimun declare anchors da mutated». No indica qué predicado emite «mutated» ni que kimun lo haga. Obligaría a asumirlo.
5. «una materialización hacia el archivo de test del plugin». Término no definido. Obligaría a inventar el artefacto y su destino.
6. «tests/test_kimun_plugin_suite.py como evidencia de tests». Ese archivo no está en Scope, que solo cita `onto` y `tests/test_plugin.py`. Obligaría a decidir si puede editarse.
7. «una clase inventada en el proyecto de prueba». No dice cuál. Obligaría a elegir el fixture.
8. La Validation omite el `refresh_manifests.py` que la pill exige tras editar un paquete. Obligaría a decidir si se ejecuta.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** `docs/modelo/deskops.md`, `decisiones.md` (M1b), entregas de M1c a M1e, `packages/specir/onto`, `tests/test_plugin.py`, `tests/fixtures/blog-store`.
- **Cambios previstos:** `verified-by-form` por clase en `onto.clj`; formas SHACL por forma de verificarse; regla para clase sin forma; tests de cumple, viola y clase inventada.
- **Dependencias:** M1b a M1e completas; binario de kimun en `/home/jp/proyectos/kimun/bin/kimun`; `refresh_manifests.py` tras editar el paquete.
- **Validaciones futuras:** los tres comandos de la Validation, en orden: test del plugin, `pkg check --lean` y la suite con `PYTHONHASHSEED=0`.

**FUTURO**
- Un humano debe resolver las ambigüedades 1 a 8 antes de ejecutar.
- Si la tabla no es expresable en SHACL, el ejecutor anota en `summary` y para. Lo decide un humano.
- Si kimun no emite «mutated» o faltan predicados de aceptación, el pedido va al desk de kimun como otro nodo.
- El commit y el cierre quedan para el ritual de closeout.
