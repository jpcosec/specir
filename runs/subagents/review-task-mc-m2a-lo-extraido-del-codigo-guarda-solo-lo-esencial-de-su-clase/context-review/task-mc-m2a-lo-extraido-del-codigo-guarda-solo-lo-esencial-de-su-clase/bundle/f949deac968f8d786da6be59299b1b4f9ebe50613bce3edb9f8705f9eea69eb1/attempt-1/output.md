## REFORMULACION
- **Propósito:** que specIR guarde en los documentos extraídos solo lo esencial de cada clase (M2a), sin cambiar los nodos que devuelve `specir impact` sobre el blog.
- **Resultado:** filtro ESENCIAL en `Planned.payload` (plan.py); `RelationDoc` sin `sitios`; `test_essential_fields.py` nuevo; expectativas de `tests/extract` actualizadas sin borrar pruebas.
- **Repo:** specir (`src/specir/extract`, `tests/extract`).
- **Límites:** no incluye M2b (lectura del detalle por ancla), M2c (sacar lo extraído de git), readers del plugin ni documentos `authored`.

## AMBIGUEDADES
1. "se deja con su valor vacío permitido" (paso 1) frente a "se agrega a ESENCIAL con un comentario" (Aclaraciones). No dice si un requerido queda vacío o entra en la tabla.
2. "todos conservan lo que ya da identidad, origen y ancla: origen, verificacion…". No dice si `verificado_por` y `evidencia`, que `payload()` escribe siempre, están en ESENCIAL. Sin eso, la prueba "ningún campo fuera de ESENCIAL" no se puede fijar.
3. "RelationDoc: sitios deja de escribirse". No dice si `sitios` viaja en `fields` o en `attributes` (`payload()` lo reenvía con `**self.attributes`), así que no está claro dónde filtrar.
4. "es el rdfs:label que lee el reader de kimun (dcterms/title hoy)". No dice qué clave leerá el reader si `title` pasa a ser la clave.
5. "no baja de 579 passed" y "El mínimo de 579 no cuenta la prueba nueva". No dice si la meta es 579 o 580.
6. La tabla de `m2-lo-esencial.md` no está en el input. Solo constan ApiOperationDoc, InterfaceControlDoc y `title` para el resto. Completar la lista de las demás clases obligaría a suponerla.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `plan.py`, `write.py`, extractores que arman campos, `tests/extract/test_blog_extraction.py`, `tests/test_impact_reaches_work_documents.py` y `m2-lo-esencial.md` (no provisto).
- **Cambios previstos:** tabla ESENCIAL; filtro en `Planned.payload`; quitar `sitios` de `RelationDoc`; `test_essential_fields.py`; expectativas actualizadas.
- **Dependencias:** requeridos vía `model_fields` con `is_required()` de sldb; `write.py:_same` compara solo los campos del plan, así que el store viejo no cambia.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract`; `… -q -n 8 tests`; pruebas de impacto con los nodos esperados.

## FUTURO
- Un humano debe verificar la tabla de `m2-lo-esencial.md` contra `decisiones.md` ("M2 con la misma regla").
- M2b y M2c son nodos aparte: lectura del detalle por ancla y regeneración del store fuera de git.
