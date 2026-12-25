## REFORMULACION

- **Propósito:** que kimun lea el spec completo de un store sldb (propiedades, entidad de cada estado o atributo y contratos de aceptación) desde `specir/` o cualquier carpeta `spec/`.
- **Resultado:** en `kimun-plugin-specir`, el lector y `onto` ajustados, un test nuevo en `tests/test_plugin.py` en verde, manifiestos refrescados y la lectura de `desk/spec/` en menos de 20 segundos.
- **Repo:** `kimun-plugin-specir` (`../../kimun-plugins/kimun-plugin-specir` desde specIR), código Clojure.
- **Límites:** no se edita specIR; quedan fuera los hallazgos M4 y `src/specir/models`.

## AMBIGUEDADES

1. "En specIR no se edita nada" frente a "el repo kimun-plugin-specir, que es de specIR": no queda claro si el plugin entra en el alcance de edición.
2. "Un documento es un nodo si su frontmatter trae la clave origen" frente a "attributes.origen no vacío": no se sabe si `origen` es clave raíz o anidada en nodos, ni qué cuenta como vacío.
3. "si el frontmatter trae entity (por ejemplo DomainEntityDoc:entity-task)": no se define el formato del valor ni qué hace `element` si falta el prefijo o la entidad no existe.
4. "solo lo es el que una capacidad cita con accepted_by": no indica dónde mirar la cita ni la forma del campo.
5. "las dos líneas de README.md y AGENTS.md que cuentan las relaciones": el Implementation Path no tiene paso para ellas y no dice qué texto poner.
6. "agrega en desk/spec/ una entidad, un estado y un atributo" y "una relación ajena sin origen": no fijan contenido, formato ni la definición de "ajena".
7. "el commit del plugin escrito como kimun-plugin-specir: seguido de su sha": no fija el mensaje exacto ni dónde se registra el MaterializationContractDoc.
8. La tercera validación no indica directorio de ejecución, y no dice qué hacer si una validación falla.
9. "la salida está en runs/repro/mc-m0e.log": ese log no está en el input.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas previstas:** `readers.clj` (`read-node!`, `read-relation!`, `model-classes`), `onto.clj`, `tests/test_plugin.py`, `README.md`, `AGENTS.md`, un fixture bajo `desk/spec/` y `.sldb/store.yaml`.
- **Cambios previstos:** patrón de `files` a `{specir,**/spec}/**/*.md`; relación `of-entity` con `:kind :object`; `read-node!` une `entity` con `of-entity`; quitar `MaterializationContractDoc` de `model-classes` y tipar `accepted_by` como `AcceptanceContract`; ejecutar `refresh_manifests.py`; añadir el test nuevo.
- **Dependencias:** binario `kimun` en `KIMUN_BIN`, pytest, entorno sin residente.
- **Validaciones futuras:** los tres comandos de Validation y la medición de la lectura de deskops bajo 20 segundos.

## FUTURO

- Un nodo ejecutor produce los cambios, el commit y su sha.
- Un humano decide el cierre (`draft` → `done`) y aprueba la redacción de README/AGENTS y de los fixtures.
- Un humano decide si los hallazgos M4 entran en alcance más adelante.
