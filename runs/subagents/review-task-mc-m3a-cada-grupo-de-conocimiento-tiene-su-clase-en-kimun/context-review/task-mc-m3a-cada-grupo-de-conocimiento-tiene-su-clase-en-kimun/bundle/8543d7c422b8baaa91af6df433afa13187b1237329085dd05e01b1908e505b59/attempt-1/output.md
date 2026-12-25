## REFORMULACION

- **Propósito:** dar a cada grupo de conocimiento de deskops (decisión, política, definición, restricción y estándar) una clase propia en kimun-plugin-specir, como paso previo a mudar átomos en M3.
- **Resultado:** en `onto.clj`, una sección ";; Knowledge (M3)" con Decision, Guideline, Term y Constraint; en `tests/test_plugin.py`, `test_each_knowledge_group_has_its_class` con tres comprobaciones; manifiestos regenerados; pytest y `kimun pkg check --lean` en verde.
- **Repo:** `/home/jp/proyectos/kimun-plugins/kimun-plugin-specir`, en un worktree propio.
- **Límites:** no tocar `migrate.sh`, no mudar átomos, no cambiar `specir.onto/Policy`, no tocar specIR. No hay pills ni átomos ligados.

## AMBIGUEDADES

1. "Tabla supuesta, a la espera del OK de JP": la asignación grupo→clase es provisional y su fuente (`m3-clases-propuestas.md`) no está en el input. Obligaría a elegir la tabla definitiva.
2. "Los manifiestos regenerados" / "Los manifiestos son los que regenera scripts/refresh_manifests.py": no se dan rutas. Habría que adivinar qué archivos cambian.
3. "armado como los tests de M1 que ya usan _store_workspace y _shape_findings": ni los tests de M1 ni las firmas de esos helpers están en el input. Habría que inventar cómo llamarlos.
4. "cuando a las cuatro se les dan las relaciones que su marca exige": no se fijan valores para accepted-by-person, checked-by-rule, implemented-by, verified-at ni evidenced-by. Habría que inventar los ejemplos, y tampoco queda claro si decision-context y decision-consequences son obligatorias.
5. "Capacidad → Capability, que ya existe" frente a "una clase por grupo de conocimiento" en Goal: no queda claro si Capability debe cubrirse en el test, que solo prueba cuatro.
6. "PersonVerifiedIsProven" y "RuleVerifiedIsProven": esos nombres de regla no aparecen en el input y `onto.clj` no se incluyó. No se puede confirmar que existan.
7. "Su definición va en skos/definition": no está claro si es anotación de la clase o propiedad obligatoria en sus instancias.
8. Validation solo lista pytest, mientras Done When exige `kimun pkg check --lean`.

## DRY-RUN

- **Lecturas previstas:** TaskDoc, `m3-grupos.yaml`, `onto.clj` (marcas existentes), `test_plugin.py` (helpers de M1), `refresh_manifests.py`.
- **Cambios previstos:** bloque ";; Knowledge (M3)" con cuatro clases y sus relaciones nuevas; un test con tres casos; manifiestos regenerados.
- **Dependencias:** tabla confirmada por JP; worktree creado; binario `/home/jp/proyectos/kimun/bin/kimun`; tests de M1 presentes.
- **Validaciones futuras:** pytest con `KIMUN_NO_RESIDENT=1` y `KIMUN_BIN`; `scripts/refresh_manifests.py`; `kimun pkg check --lean` debe dar ok.

Nada de esto se ejecuta aquí.

## FUTURO

- JP confirma o corrige la tabla de grupos.
- JP decide si Capability entra en el test o queda como clase existente.
- La migración de átomos y su script corresponden a otro nodo, fuera de esta tarea.
