**REFORMULACION**
- **Propósito:** que los extractores de specIR guarden en el store solo lo esencial de cada clase, según `m2-lo-esencial.md`, sin cambiar los nodos que devuelve `specir impact`.
- **Resultado:** un filtro ESENCIAL aplicado en `Planned` (plan.py); `RelationDoc` deja de escribir `sitios`; `tests/extract` pasa con `test_essential_fields.py` nuevo; la suite queda en al menos 579 passed.
- **Repo:** specIR (`src/specir/extract`, `tests/extract`).
- **Límites:** no incluye la lectura del detalle por ancla (M2b), la salida de lo extraído de git (M2c), los readers del plugin ni los documentos authored.

**AMBIGUEDADES**
1. "Si el modelo pide un campo que la tabla quita, se deja con su valor vacío permitido" frente a "Si un requerido no está en ESENCIAL, se agrega a ESENCIAL": son dos reglas distintas para el mismo caso y no dice cuál manda.
2. "Los extractores no se modifican salvo que una prueba lo exija" frente a Goal, "Los extractores de specIR escriben… dejan de escribirse": no queda claro si basta el filtro en Planned o si los extractores deben dejar de calcular esos campos.
3. "Se copia de m2-lo-esencial.md" y "origen, verificacion, los anchors o refs": no define las claves exactas, y el contenido del archivo no está en el input, así que no puedo verificar la copia.
4. "title… es el rdfs:label que lee el reader de kimun (dcterms/title hoy)": no dice si el reader debe cambiar de `dcterms/title` a `rdfs:label` o si basta con la clave `title`.
5. "no baja de 579 passed" y "El mínimo de 579 no cuenta la prueba nueva": no está claro si el umbral es 579 o 580 con la prueba nueva incluida.
6. Paso 6 dice "tests/test_impact*.py (o el que exista)" y las Aclaraciones dan `test_impact_reaches_work_documents.py`: no está claro cuál es el archivo.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** `m2-lo-esencial.md`, `decisiones.md`, `plan.py`, `write.py`, los extractores, `tests/extract/test_blog_extraction.py`, `tests/test_impact_reaches_work_documents.py` y los modelos de sldb (`model_fields`).
- **Cambios previstos:** tabla ESENCIAL (en plan.py o essential.py); filtro en `Planned`; quitar `sitios` de `RelationDoc`; actualizar expectativas en `tests/extract`; crear `test_essential_fields.py`.
- **Dependencias:** modelos de sldb, `write.py:_same` (compara solo los campos del plan) y el reader de kimun para `title`.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract`; la suite completa con `-n 8`; conteo ≥ 579; pruebas de impacto sin cambios en nodos.

**FUTURO**
- Un humano debe confirmar que la tabla copiada coincide con `m2-lo-esencial.md`.
- Un humano decide si el cambio del reader de kimun (`dcterms/title` → `rdfs:label`) entra en esta tarea o en otra.
- M2b y M2c los produce otro nodo.
