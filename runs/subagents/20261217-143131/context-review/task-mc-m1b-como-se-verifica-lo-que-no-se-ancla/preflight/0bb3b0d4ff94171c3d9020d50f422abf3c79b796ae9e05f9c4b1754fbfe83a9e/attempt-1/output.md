REFORMULACION
- Propósito: decidir cómo se verifica cada clase del spec que no puede anclarse a código (arquitecturas, estilos de interfaz, ADR, objetivos de negocio), para que la puerta "implementado" (M1f) tenga criterio.
- Resultado: tabla clase por clase en docs/modelo/deskops.md con una de cuatro formas de verificación: (1) ancla a código (operación, entidad, política, pantalla); (2) regla sobre el grafo para arquitectura; (3) por partes para estilos o documentos compuestos; (4) aceptación de una persona para ADR u objetivos de negocio.
- Repo: specir (/home/jp/proyectos/SLDB_1/specir), ruta del documento: docs/modelo/deskops.md.
- Límites: solo la decisión y la tabla. Fuera de alcance: implementar la verificación. Dependencia declarada: task-mc-m0-cerrar-lo-abierto. Cierre: JP acepta la tabla y ninguna clase de specir/onto queda sin forma de verificarse.

AMBIGUEDADES
1. "Cada clase del spec tiene declarada una de las formas de verificarse." No indica qué es "el spec" ni dónde está su lista de clases; obligaría a inventar el inventario de clases.
2. "ninguna clase de specir/onto queda sin forma de verificarse" mezcla dos repos o espacios (specir y onto) sin precisar si ambos entran en la tabla de docs/modelo/deskops.md; obligaría a decidir el alcance.
3. "Propuesta a JP, con un ejemplo de cada una" y "JP acepta, corrige o agrega" no dicen si las cuatro formas son cerradas o si JP puede añadir una quinta; esto afecta si una clase puede quedar fuera de las cuatro.
4. "Ejemplo de cada una" no especifica si los ejemplos deben ser clases reales del spec o ilustrativos; obligaría a elegir.
5. "(3) por sus partes... está implementado cuando lo están los elementos que lo forman" no define qué elementos ni con qué regla de agregación; obligaría a inventarla.

DRY-RUN
- Lecturas hipotéticas: docs/modelo/deskops.md (si existe), desk/drawer/plans/modelo-coherente/README.md, docs/modelo/README.md, y el inventario de clases de specir/onto que el ejecutor localice.
- Cambios previstos: crear o editar docs/modelo/deskops.md con una tabla clase | forma de verificación | justificación | ejemplo; y reflejar la aceptación de JP.
- Dependencias: task-mc-m0-cerrar-lo-abierto debe estar cerrada; las pills de guardrail exigen no repetir código en el spec y consultar primero el estándar existente.
- Validaciones futuras: comprobar que cada clase del inventario aparece en la tabla con exactamente una forma; que no quedan clases sin forma; y que JP aprueba la tabla.
- Nada ejecutado.

FUTURO
- JP decide si acepta, corrige o agrega las cuatro formas y los ejemplos propuestos.
- Un nodo posterior (M1f, puerta "implementado") consumirá la tabla para decidir cómo marcar cada clase.
- Un humano confirma el cierre de la tarea.
