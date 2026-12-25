REFORMULACION
Propósito: Ejecutar un preflight de la tarea `task-mc-m1c-el-estado-de-un-elemento-del-spec` para verificar la claridad y viabilidad antes de la ejecución real.
Resultado: Un documento de revisión que identifica ambigüedades y un plan de ejecución hipotético (DRY-RUN).
Repo: `specir` (específicamente `kimun-plugin-specir`).
Límites: Solo análisis estático del texto proporcionado. No se ejecutan tests, ni se modifica código, ni se consulta historial externo.

AMBIGUEDADES
1. "Todo va al final de packages/specir/onto/src/specir/onto.clj"
   - Cita: "Todo va al final de packages/specir/onto/src/specir/onto.clj"
   - Inversión: ¿Se refiere estrictamente al final del archivo existente o se permite reorganización? El ejecutor debe saber si debe buscar una sección específica o simplemente append.

2. "Modelo a copiar: components/scxml/test/kimun/scxml/item_lifecycle.clj del repo kimun"
   - Cita: "Modelo a copiar: components/scxml/test/kimun/scxml/item_lifecycle.clj del repo kimun"
   - Inversión: ¿Cuál es la ruta exacta de este repo `kimun` respecto al directorio de trabajo actual? El input asume acceso directo a esa estructura, pero no se proporciona la ruta relativa ni absoluta.

3. "kimun next op-ok --advance --event implement escribe el cambio en kimun/specir/onto.clj del proyecto"
   - Cita: "kimun next op-ok --advance --event implement escribe el cambio en kimun/specir/onto.clj del proyecto"
   - Inversión: ¿Qué se entiende por "el proyecto" en el contexto del preflight? ¿Es el repo `kimun-plugin-specir` o un proyecto de prueba temporal? Esto afecta cómo se valida el "Done When".

DRY-RUN
1. Lecturas: El ejecutor leería `packages/specir/onto/src/specir/onto.clj` para identificar el punto de inserción. Leería `tests/test_plugin.py` para entender las fixtures `_declared_workspace` y `_shape_findings`. Buscaría `components/scxml/test/kimun/scxml/item_lifecycle.clj` en el repo `kimun` (asumiendo ruta accesible).
2. Cambios previstos:
   - En `onto.clj`: Agregar `[vocab.scxml :as scxml]` a `:require` y `"1.0.0"` a `:requires` en `pkg.edn`.
   - En `onto.clj`: Definir conceptos `por-implementar`, `implementado`, `retirado` y el esquema `SpecStatus`.
   - En `onto.clj`: Implementar la máquina de estados SCXML (`SpecLifecycle`) con transiciones `implement`, `reopen`, `retire`.
   - En `onto.clj`: Añadir formas Shex `SpecStatusIsKnown`, `DeclaredElementHasAStatus`, etc.
   - En `pkg.edn`: Actualizar dependencias.
   - En `test_plugin.py`: Añadir test que invoque `kimun next` y valide violaciones/advertencias.
3. Dependencias: Requiere `kimun` binario disponible en `$KIMUN_BIN`. Requiere `pytest` y dependencias de specIR.
4. Validaciones futuras: Ejecutar `pytest -q tests/test_plugin.py` y `kimun pkg check --lean`. Verificar que el commit generado en `kimun-plugin-specir` tenga el SHA correcto en los `references`.

FUTURO
- Otro nodo (M1f, M1e, M1g) define qué exige cada transición, anclas y versiones.
- Un humano valida la ejecución de los tests y confirma el commit SHA para cerrar la tarea.
- El ejecutor futuro debe resolver la ruta del repo `kimun` para copiar el modelo SCXML.
