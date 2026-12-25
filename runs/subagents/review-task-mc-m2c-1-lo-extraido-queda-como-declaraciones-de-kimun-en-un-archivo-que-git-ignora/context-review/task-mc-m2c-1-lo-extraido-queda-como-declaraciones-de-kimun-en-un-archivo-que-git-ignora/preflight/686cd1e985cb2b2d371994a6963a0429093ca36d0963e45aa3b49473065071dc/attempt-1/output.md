## REFORMULACION

- **Propósito:** que lo extraído de sldb no se versione en git, sino que viva como declaraciones de kimun ignoradas por git (M2).
- **Resultado:** el subcomando `specir extract kimun` escribe `<project>/kimun/specir/extraido.clj` (contexto `specir.extraido`) con las proposiciones que leen los readers del store, más la pasada como `prov/Activity` con `wasGeneratedBy` por sujeto. Añade la ruta al `.gitignore` y no cambia el veredicto de shapes.
- **Repo:** specIR (`src/specir/extract/to_kimun.py`, `src/specir/cli.py`, `docs/modelo/extraido-en-kimun.md`, `tests/extract/test_to_kimun.py`).
- **Límites:** no cambia los extractores ni `write.py`, no toca `specir impact` (M2c-2) ni `scripts/migrate.sh`.

## AMBIGUEDADES

1. "las rutas se toman del lock del proyecto si las tiene; si no, de KIMUN_PLUGIN_SPECIR o <SPECIR_WORKSPACE>/../../kimun-plugins/…". No define el orden entre env y ruta relativa, ni qué pasa si ninguna existe. Obligaría a inventar la prioridad y el fallo.
2. "Si kimun no ofrece vaciarlo, se borra el archivo y se crea de nuevo con kimun" frente a "nunca se escribe el .clj a mano". No dice cómo crear el archivo con `ns` solo con kimun si `kimun edit` no lo admite.
3. "Las que no se pueden escribir como forma van al Report como pendientes." No dice qué proposiciones son no escribibles ni cómo se representan en `Report`, que tampoco tiene estructura definida.
4. "sha el commit del árbol extraído (commit= o git rev-parse HEAD del store)". Si `--commit` difiere de HEAD, no se indica cuál gana. Tampoco qué hacer si el store no es repo git.
5. "Copia ... a un directorio temporal bajo git". No dice qué se inicializa ni con qué identidad.
6. "Por cada sujeto, (prov/wasGeneratedBy <sujeto> extraction-<sha12>)". No aclara si la propia pasada queda excluida.
7. "Los hallazgos de shapes ... son los mismos" frente a "el veredicto de shapes no cambia". Los dos lados del test difieren en readers, así que la comparación exacta no está definida.
8. "kimun real y skip si no está". Si el test se salta, la validación no dice si cuenta como pasada.

## DRY-RUN

Sin ejecutar nada.

- **Lecturas previstas:** `m2-lo-esencial.md`, `m2c-borrador.md`, `main_spec` de `migrate.sh`, `tests/test_migrate.py`, `cli.py` y el fixture `blog-store` del plugin.
- **Cambios previstos:** crear `to_kimun.py`, añadir el subcomando en `cli.py`, crear el doc y el test; en el proyecto destino, añadir la línea en `.gitignore`.
- **Dependencias:** binario `kimun`, paquete `kimun-plugin-specir`, fixture `blog-store`.
- **Validaciones futuras:** el pytest indicado; `git status --porcelain` sin `extraido.clj`; `declare read` lo carga; `wasGeneratedBy` por sujeto; hallazgos de `kimun doctor` iguales a los de la copia; segunda corrida idéntica.

## FUTURO

- Medir si kimun acepta un `(do ...)` único (decisión por dato, no por ambigüedad).
- Definir la política de pendientes y los criterios de tamaño de lote, en cuanto se mida.
- Decidir a un humano qué fuente de rutas gana por defecto cuando el lock y el entorno difieren.
