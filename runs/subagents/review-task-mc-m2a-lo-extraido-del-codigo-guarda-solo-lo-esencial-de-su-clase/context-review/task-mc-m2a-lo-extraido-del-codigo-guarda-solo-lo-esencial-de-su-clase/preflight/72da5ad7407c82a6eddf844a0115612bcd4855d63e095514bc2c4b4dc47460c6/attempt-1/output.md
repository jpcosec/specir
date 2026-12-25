## REFORMULACION
- **Propósito:** que los extractores de specIR guarden solo lo esencial de cada clase (identidad, título, origen, ancla, relaciones y campos propios), sin cambiar los nodos que devuelve `specir impact` sobre el blog.
- **Resultado:** un filtro único ESENCIAL en `plan.py` aplicado antes de escribir; `RelationDoc.sitios` deja de escribirse; `write.py` no cuenta como cambio la ausencia de campos; tests nuevos y actualizados en `tests/extract`.
- **Repo:** specIR (`src/specir/extract`, `tests/extract`, tests de impacto).
- **Límites:** no incluye lectura de detalle por ancla (M2b), ni sacar lo extraído de git (M2c), ni readers del plugin, ni documentos authored.

## AMBIGUEDADES
1. "Se copia de m2-lo-esencial.md": ese archivo no está en el input. Solo se listan `ApiOperationDoc`, `InterfaceControlDoc` y "El resto de los modelos… title". Habría que inventar la lista de campos de los demás modelos.
2. "lo que el modelo de sldb exige como requerido… queda en la tabla con una nota y se reporta": no dice qué campos son requeridos ni dónde va la nota.
3. Rationale: "el título se guarda como rdfs:label"; paso 1: `title` en el payload. No dice si `title` se queda en el payload, pasa a `rdfs:label` o ambas cosas.
4. Paso 4: "write.py no lo cuenta como cambio" y "Una pasada… sí quita esos campos". No dice qué mecanismo ni quién dispara esa pasada.
5. Paso 6: "tests/test_impact*.py (o el que exista)" no identifica el archivo, y no consta si el mínimo de 579 incluye el test nuevo.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `m2-lo-esencial.md`, `decisiones.md`, `plan.py`, `write.py`, los extractores, `test_blog_extraction.py` y los tests de impacto.
- **Cambios previstos:** crear la tabla ESENCIAL (en `plan.py` o `essential.py`); filtrar el payload en `Planned`; dejar de escribir `sitios`; ajustar la detección de cambios en `write.py`; actualizar expectativas en `tests/extract` sin borrar pruebas; crear `test_essential_fields.py` sobre el blog.
- **Dependencias:** la tabla de `m2-lo-esencial.md` y el fixture del blog. No depende de M2b ni M2c.
- **Validaciones futuras:** los dos comandos pytest de Validation; conteo ≥579 passed; impacto sin cambiar nodos esperados; si una expectativa depende de un campo quitado, detenerse y reportarlo.

## FUTURO
- Otro nodo: revisar si los readers del plugin toleran campos ausentes (fuera de scope aquí).
- Otros nodos: M2b (lectura de detalle por ancla) y M2c (sacar lo extraído de git).
- Decisión humana: el mecanismo de la pasada de migración sobre stores viejos, si no se define en el encargo.
