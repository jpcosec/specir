## REFORMULACION

- **Propósito:** que los extractores de specIR guarden de cada elemento solo lo esencial de su clase (identidad, título, origen, ancla de código, relaciones y campos propios), sin escribir `description`, `framework`, `serializer`, `component`, `kind`, `event`, `statement` ni `RelationDoc.sitios`. `specir impact` debe dar los mismos nodos que antes.
- **Resultado:** un filtro `ESENCIAL` aplicado en `Planned` (plan.py) antes de escribir, `write.py` sin contar campos ausentes como cambio de payload, expectativas de `tests/extract` actualizadas y un `test_essential_fields.py` nuevo. Se cumple si `tests/extract` pasa y la suite de specIR queda en 579 passed o más.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** fuera de alcance la lectura del detalle por ancla (M2b), la salida de lo extraído de git (M2c), los readers del plugin y los documentos `authored`. No borrar pruebas. Si una expectativa de impacto depende de un campo quitado, detenerse y reportarlo.

## AMBIGUEDADES

1. "La tabla de lo esencial por clase está en desk/drawer/plans/modelo-coherente/m2-lo-esencial.md": ese archivo no viene en el input. Solo se conocen algunos modelos. Obligaría a inventar la lista completa de campos por modelo.
2. "ScreenDoc" en el paso 1, pero en `PREFIXES` el modelo es "InterfaceScreenDoc": no se sabe cuál tabular.
3. "Si el modelo pide un campo que la tabla quita, se deja con su valor vacío permitido. Si no tiene ninguno, queda en la tabla con una nota y se reporta": no dice qué nota ni dónde, y obliga a inventar el formato.
4. "Los extractores pueden seguir calculando lo que calculan" frente a "los extractores que arman los campos" en Scope: no queda claro si los extractores se modifican o solo se filtra en `Planned`.
5. "Una pasada sobre un store viejo sí quita esos campos": `write.py` solo compara los campos del plan (`_same`) y no tiene una acción de eliminar campos. Obligaría a inventar el mecanismo de borrado.
6. "el título se guarda como rdfs:label y se recalcula en cada pasada": no se define en qué clave del payload va ni cómo se recalcula.
7. "test_id y accessible_name si existen": no dice qué pasa cuando el modelo no los tiene.
8. "tests/test_impact*.py (o el que exista para specir impact)" y "el fixture que ya usa test_blog_extraction.py": ninguno está en `files`, así que no se sabe qué archivos leer.

## DRY-RUN

Sin ejecutar nada; así lo haría un ejecutor futuro:

- **Lecturas:** el TaskDoc, `m2-lo-esencial.md`, `decisiones.md`, `plan.py`, `write.py`, `tests/extract/` y el fixture del blog.
- **Cambios previstos:** una tabla `ESENCIAL` (en plan.py o `essential.py`); `Planned.payload()` filtra con ella; se quita `sitios` de `RelationDoc`; `write.py` ajusta la comparación; se actualizan las pruebas que leen campos quitados; se crea `test_essential_fields.py`.
- **Dependencias:** la tabla de `m2-lo-esencial.md` (pendiente de leer); la API de sldb (`apply_batch`, `load_runtime_documents`); la tarea padre `task-mc-m2-extraccion-liviana`.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest -q tests/extract`; `... -n 8 tests`; pruebas de impacto sin cambiar nodos esperados.

## FUTURO

- Que la tabla `ESENCIAL` quede completa y aprobada por JP, o que un nodo la extraiga de `m2-lo-esencial.md`.
- Decidir si el borrado de campos heredados en stores viejos lo hace este task o un nodo aparte.
- Lo que queda fuera de alcance (M2b, M2c, readers del plugin), que lo deciden otros nodos o JP.
