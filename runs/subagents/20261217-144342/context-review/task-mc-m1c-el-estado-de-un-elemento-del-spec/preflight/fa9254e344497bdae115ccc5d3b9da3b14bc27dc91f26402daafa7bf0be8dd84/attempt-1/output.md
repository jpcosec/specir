REFORMULACION

- Propósito: que kimun sepa qué estado tiene un elemento del spec y qué transiciones admite. Rationale: el spec se declara antes que el código, en estado "por implementar", y pasa a "implementado" cuando se comprueba.
- Resultado: en kimun-plugin-specir, declarar en onto.clj la relación spec-status, el ConceptScheme SpecStatus (por-implementar, implementado, retirado) y una máquina SCXML sobre SpecElement; transiciones implement, reopen y retire (retirado es final); formas que dan Violation si el estado está fuera del esquema y Warning si un elemento de origen declarado no tiene estado; el estado se declara en un .clj del proyecto con la forma (spec-status <término> <estado>).
- Repo: ../../kimun-plugins/kimun-plugin-specir (desde la raíz de specIR), editado directamente. Archivos: packages/specir/onto y tests/test_plugin.py. Modelo de referencia: kimun/desk.clj (desk/status, esquema desk/TaskStatus).
- Límites: no incluye qué exige cada transición (M1f), anclas (M1e) ni versiones (M1g); no añade campos a los modelos Python de specIR. Los elementos de origen observado o derivado no requieren estado.

AMBIGUEDADES

1. "y del esquema SpecStatus (Violation)" — el input no dice qué comprueba exactamente la forma de violación (¿cualquier valor de spec-status fuera de los tres conceptos?, ¿también un valor en un término no SpecElement?). Obligaría a inventar la regla de validación exacta.
2. "un elemento con origen declarado y sin estado es Warning" — no define cómo se determina el "origen declarado" frente a "observado o derivado" en los datos existentes; obligaría a inventar el campo o criterio que lo distingue.
3. "El estado se declara en un .clj del proyecto" — no se nombra el archivo concreto ni su ubicación; obligaría a elegirlo.
4. "Evidencia de cierre ... (c) un MaterializationContractDoc (deskops add materialization)" — no se indica el contenido ni el formato de ese documento más allá del target_identity; obligaría a inventarlo.
5. "--advance lo deja implementado" — no se especifica si --advance es una opción existente de kimun next o si debe implementarse; obligaría a suponer su comportamiento.

DRY-RUN

- Lecturas previstas: onto.clj y tests/test_plugin.py del plugin; kimun/desk.clj del repo kimun como modelo; el ejemplo de desk/status y desk/TaskStatus.
- Cambios previstos (no ejecutados): añadir en onto.clj la relación spec-status, el ConceptScheme SpecStatus, la SCXML con sh/targetClass SpecElement y sh/path spec-status; añadir tests en tests/test_plugin.py para next, advance, violación y advertencia.
- Dependencias: depende de task-mc-m0-cerrar-lo-abierto; requiere el binario kimun en /home/jp/proyectos/kimun/bin/kimun.
- Validaciones futuras: pytest de tests/test_plugin.py con KIMUN_BIN; kimun pkg check --lean; PYTHONHASHSEED=0 pytest de tests/test_kimun_plugin_suite.py; luego commit citado como kimun-plugin-specir:<sha> y el MaterializationContractDoc.

FUTURO

- Decidir la ubicación y nombre del .clj de proyecto donde se declara el estado.
- Decidir el criterio de "origen declarado" frente a "observado o derivado".
- Producir el commit en kimun-plugin-specir y el MaterializationContractDoc con su contenido.
- Confirmar si --advance existe en kimun o debe implementarse.
