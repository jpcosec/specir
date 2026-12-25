## REFORMULACION

- **Propósito:** que lo extraído (`specir/extracted/` y `specir/anchors/`) quede fuera de git en el proyecto analizado sin que `specir impact` cambie, y retirar el respaldo por `description` que dejó M2b.
- **Resultado:** `write.py` añade esas dos rutas al `.gitignore` del proyecto solo si está en un repo git. `impact.py` y `_flag_moved_legacy` leen solo `anchors`. Nueva prueba `tests/extract/test_extracted_is_ignored.py`, sin mocks.
- **Repo:** specir.
- **Límites:** no mover impact a kimun, no cambiar extractores, no resolver stores con documentos ausentes tras un clone (solo reportarlos).

## AMBIGUEDADES

1. "agrega specir/extracted/ y specir/anchors/ al .gitignore del proyecto analizado": no dice si estas rutas son relativas a la raíz del `.sldb` o a la raíz git cuando no coinciden, ni qué hacer si el `.sldb` está en una subcarpeta. Obliga a inventar la detección del repo.
2. "Si una prueba dependía del respaldo, se corrige para que extraiga de nuevo": no identifica qué prueba. Obliga a decidir si se cambia la prueba o el fixture.
3. "tests/extract y tests/test_impact_reaches_work_documents.py" (Scope) frente a "tests/test_extract_python_cli.py" (Validation): la segunda no está en el alcance. Y "la suite completa no tiene fallos nuevos" usa una cifra de antes de M4g y M6 (593). Obliga a fijar la línea base.
4. "el blog de tests/fixtures/blog_app o el de test_extract_python_cli": la elección del fixture queda abierta.
5. "work_documents_for_files o affected": no fija qué función comparar.
6. "lo mismo que con lo extraído versionado" (Done When) frente a "una copia idéntica donde se borra .gitignore antes de extraer" (paso 3): son dos líneas base distintas.
7. "Como cada pasada regenera lo extraído, ese respaldo ya no hace falta": en `_apply_planned`, un nodo existente no verificado solo se reescribe si cambia. El input no dice qué pasa con un store viejo sin `anchors`.

## DRY-RUN

- **Lecturas:** TaskDoc, `write.py`, `impact.py`, las pruebas citadas, los fixtures nombrados. `m2-lo-esencial.md` se cita pero no viene en el input.
- **Cambios previstos:** en `write.py`, el añadido al `.gitignore` y la limpieza de `_flag_moved_legacy`. En `impact.py`, `_anchor_names_of`, `nodes_for_files` y el fallback de `_hits_for_file`. Pruebas corregidas y una nueva.
- **Dependencias:** git disponible en el fixture copiado; API de sldb (`apply_batch`, `anchors_resolve`, `indexed_payloads`).
- **Validaciones futuras (hipotéticas, no ejecutadas):** el comando de pytest del Validation con `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1`; `git status --porcelain` vacío bajo las rutas ignoradas; salidas completas de `impact` iguales con y sin `.gitignore`; suite completa frente a main.

## FUTURO

- Decidir cómo se reporta un store con documentos ausentes tras un clone ("se reporta").
- Decidir si los stores ya escritos con respaldo por `description` se migran o se regeneran.
- Respuesta de SLDB sobre la autoridad por cambio, pedida en su inbox el 2026-12-17 según el comentario de `write.py`.
