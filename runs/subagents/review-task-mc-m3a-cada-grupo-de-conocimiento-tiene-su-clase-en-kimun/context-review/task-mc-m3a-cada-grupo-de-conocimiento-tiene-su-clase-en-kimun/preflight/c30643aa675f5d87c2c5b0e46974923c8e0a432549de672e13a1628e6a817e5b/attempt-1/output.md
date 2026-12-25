## REFORMULACION
- **Propósito:** que cada grupo de conocimiento de M3 (decisión, política, definición, restricción/estándar) tenga una clase destino en kimun-plugin-specir, antes de mudar sus 162 átomos.
- **Resultado:** una sección ";; Knowledge (M3)" en `onto.clj` con Decision, Guideline, Term y Constraint, y el test `test_each_knowledge_group_has_its_class` con tres comprobaciones. Los manifiestos se regeneran.
- **Repo:** `/home/jp/proyectos/kimun-plugins/kimun-plugin-specir`, en un worktree propio.
- **Límites:** no tocar `migrate.sh`, no mudar átomos, no cambiar `specir.onto/Policy`, no tocar specIR. La tabla de grupos es provisional hasta el OK de JP.

## AMBIGUEDADES
1. "Tabla supuesta, a la espera del OK de JP": las clases dependen de un mapeo no confirmado, y no se dice qué pasa con "otro" y "no sé" más allá de no mudarlos.
2. "Los manifiestos' son los que regenera scripts/refresh_manifests.py": no se listan cuáles se regeneran.
3. "armado como los tests de M1 que ya usan _store_workspace y _shape_findings": no hay firmas ni ejemplo, así que la forma del test habría que inventarla.
4. "con dos relaciones nuevas declaradas igual que accepted-by-person": no se dan dominio, rango ni tipo de valor de `decision-context` y `decision-consequences`.
5. "Su definición va en skos/definition": no se indica si esa propiedad existe ni cómo declararla.
6. "Una norma externa se cita con dcterms/conformsTo": no queda claro si es obligatoria para Constraint ni si la prueba (b) la exige.
7. "cuando a las cuatro se les dan las relaciones que su marca exige": no se dan los valores de `implemented-by`, `verified-at`, `evidenced-by`, `checked-by-rule` ni `accepted-by-person`.
8. "capacidad → Capability, que ya existe": Capability no aparece ni en la sección nueva ni en el test, y no se dice si hay que hacer algo con ella.
9. "kimun pkg check --lean da ok": no se da la ruta del binario, y el comando de pkg check no figura en Validation.
10. Los casos (a) y (b) cubren solo Decision y Constraint: no se dice si Guideline y Term necesitan caso negativo.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** `m3-grupos.yaml`, `onto.clj` (marcas existentes), `test_plugin.py` (patrón de M1), `scripts/refresh_manifests.py`, y `m3-clases-propuestas.md`, que no viene en el input, así que no puedo verificar su contenido.
- **Cambios previstos:** bloque nuevo en `onto.clj` con 4 clases y 2 propiedades; test nuevo en `test_plugin.py` con 3 comprobaciones.
- **Ejecución prevista:** `python3 scripts/refresh_manifests.py` y luego `kimun pkg check --lean`.
- **Dependencias:** OK de JP sobre la tabla; binario `kimun` en `/home/jp/proyectos/kimun/bin/kimun`.
- **Validaciones futuras:** `pytest` con `KIMUN_NO_RESIDENT=1` y `KIMUN_BIN`; `pkg check` en ok.

## FUTURO
- JP confirma o corrige la tabla de grupos y el tratamiento de "otro" y "no sé".
- Se definen valores y dominios de las propiedades y de las marcas de verificación (decisión de diseño).
- Se decide qué hacer con Capability.
- Se elige el nombre del worktree y de la rama.
- Un nodo ejecutor escribe `onto.clj` y el test.
