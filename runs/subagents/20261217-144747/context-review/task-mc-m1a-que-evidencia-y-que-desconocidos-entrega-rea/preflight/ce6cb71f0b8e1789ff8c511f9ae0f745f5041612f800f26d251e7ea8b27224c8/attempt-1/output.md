REFORMULACION
- Propósito: producir docs/modelo/rea.md con salida real de REA que muestre qué campos tiene una evidencia y un desconocido, y decidir cuáles toma specIR.
- Resultado: un documento con una evidencia y un desconocido reales (herramienta y argumentos que los produjeron), más una tabla que cubra todos los campos de ambos, indicando significado, correspondencia en PROV-O (o "sin correspondencia") y decisión de tomarlo o no, con motivo.
- Repo: specIR (/home/jp/proyectos/SLDB_1/specir), sobre el fixture tests/fixtures/blog_frontend.
- Límites: solo se escribe docs/modelo/rea.md. REA se usa una vez para aprender de su salida; specIR no depende de ella. Fuera de alcance: declarar clases en la ontología (M1d). Dependencia previa: task-mc-m0-cerrar-lo-abierto.

AMBIGUEDADES
1. "Se toma si sirve para una de tres cosas: citar la evidencia desde más de un hecho, saber de dónde salió, o cerrar un desconocido". No define qué cuenta como "sirve" ni cómo se verifica cada una de las tres condiciones; obligaría a inventar el criterio de decisión por campo.
2. "analyze_javascript_application o analyze_web_bundle". No indica cuál usar si ambas funcionan ni qué diferencia hay; obligaría a elegir la herramienta arbitrariamente.
3. "Registrar un desconocido con record_unknown". No especifica qué desconocido registrar ni con qué argumentos; obligaría a inventar el contenido del ejemplo.
4. "Si REA no puede analizar el fixture ... se le pregunta a JP si se prueba con otra aplicación". Indica el camino de fallo, pero no el formato del error a guardar en el documento.

DRY-RUN
- Lecturas: tests/fixtures/blog_frontend en specir; el contenido actual de docs/modelo/rea.md (si existe); referencias desk/drawer/plans/modelo-coherente/README.md y docs/modelo/README.md.
- Cambios previstos: crear docs/modelo/rea.md con secciones de evidencia real, desconocido real (con herramienta y argumentos) y tabla de campos. La exportación con export_evidence_bundle iría a una carpeta temporal fuera del repo.
- Dependencias: REA disponible vía MCP; fixture presente; task-mc-m0 cerrada.
- Validaciones futuras: el documento contiene una evidencia y un desconocido con herramienta y argumentos; la tabla cubre todos los campos de ambos; cada campo tiene significado, correspondencia PROV-O y decisión con motivo. Si el análisis falla, el error queda registrado y la tarea no se cierra.

FUTURO
- Un ejecutor o JP debe elegir la herramienta de análisis y definir el desconocido a registrar (ambigüedades 2 y 3 se resuelven fuera de este preflight).
- JP decide si se usa otra aplicación si REA falla sobre el fixture.
- JP decide, si hace falta, los criterios para "sirve" (ambigüedad 1).
