**REFORMULACION**

- **Propósito:** que lo extraído no se versione en el proyecto analizado, y que `specir impact` dé el mismo resultado que antes.
- **Resultado:** al escribir un plan, si la raíz del proyecto (donde está `.sldb`) está en un repo git, se añaden `specir/extracted/` y `specir/anchors/` a su `.gitignore`. Se quita el respaldo por `description` en `impact.py` y `write.py`, y se añade una prueba que verifica el ignorado y la equivalencia de `impact`.
- **Repo:** specIR (`src/specir/extract/write.py`, `src/specir/impact.py`, `tests/extract/`, `tests/test_impact_reaches_work_documents.py`).
- **Límites:** no se mueve `impact` a kimun (eso es M7) y no se cambian los extractores.

**AMBIGUEDADES**

1. "si la raíz del proyecto (la carpeta que tiene el .sldb) está en un repo git": el input no dice cómo detectar que está en git (`.git` en esa carpeta, o en un padre).
2. "Si una prueba dependía del respaldo, se corrige para que extraiga de nuevo": no nombra qué pruebas podrían depender de él; habría que adivinarlas.
3. "el blog de tests/fixtures/blog_app o el de test_extract_python_cli": el input deja dos fixtures posibles sin elegir una.
4. "work_documents_for_files o affected": no se decide cuál de las dos funciones es la que se compara.
5. "último main: 593 passed, 9 skipped, 1 xfailed antes de M4g y M6": la línea base es anterior a cambios posteriores; no hay cifra vigente para comparar "fallos nuevos".
6. La validación no incluye la suite completa, pero el paso 4 la exige. Esto es una contradicción, no una falta de datos.
7. "Si sldb necesita algo más para un store con documentos ausentes tras un clone... se reporta": no define qué condición activa el reporte ni a quién.

**DRY-RUN** (hipotético, sin ejecutar)

- **Lecturas:** `write.py`, `impact.py`, `tests/test_impact_reaches_work_documents.py` y las pruebas de `tests/extract`, para localizar `_anchor_names_of`, `nodes_for_files`, `_flag_moved_legacy` y los comentarios "el respaldo se va con M2c".
- **Cambios previstos:** detección de repo git y escritura idempotente en `.gitignore`; eliminar lecturas por `description`; nueva prueba sin mocks que haga `git init` sobre una copia de fixture, extraiga, compruebe `git status --porcelain` y compare las salidas completas de `impact` con y sin `.gitignore`.
- **Dependencias:** la API de extracción que usan las pruebas actuales, y el fixture elegido.
- **Validaciones futuras:** el comando de la sección Validation, más la suite completa frente a una línea base de `main` medida en el momento.

**FUTURO**

- Qué fixture usar y qué función de `impact` comparar (decisión humana).
- Qué condición dispara el reporte de documentos ausentes tras un clone, y a quién se reporta.
- Cifra base de `main` para la suite completa, y si la suite completa entra en la validación obligatoria.
- Cuándo mover `impact` a kimun (M7).
