## REFORMULACION

- **Propósito:** que `_found` en `src/specir/extract/control_check.py` escriba `refutado` solo cuando la página se miró y el control no está. Hoy también lo escribe cuando la página tarda o el navegador falla.
- **Resultado:** `_found` atrapa solo `TimeoutError`, importado dentro de la función. Tras el timeout responde con `locator.count() > 0`. Las demás excepciones suben. Se añaden dos tests en `tests/extract/test_control_check_playwright.py`.
- **Repo:** specir, validación en robocop2 (con Chromium).
- **Límites:** no subir `timeout_ms` de los tests, no cambiar `check_controls` ni los modelos.

## AMBIGUEDADES

1. "Si se acaba el tiempo no responder False: seguir a return locator.count() > 0". No dice qué pasa si tras el timeout `count()` da 0. Ese caso devolvería `False` y, por tanto, `refutado`, aunque la página no se haya mirado. Obligaría a inventar si cuenta como "miró", según el Goal: "refutado se escribe solo si se miró la página".
2. "Atrapar solo TimeoutError de playwright.sync_api, importada dentro de la función". No indica si "la función" es `_found` o `check_controls`.
3. Validation: "../.venv/bin/python" y sin `PYTHONHASHSEED`. El pill pruebas-por-nivel dice "No usar el .venv del repo" y "usan el Python de anaconda y PYTHONHASHSEED=0". Obligaría a elegir entre ambos.
4. "Los dos tests nuevos fallan con el código anterior". No hay paso para reproducir el fallo previo. El log "runs/repro/ui-t7-control-refutado.log" se cita, pero no está en el input.
5. "con la página cerrada, evaluate_page lanza una excepción". No dice de qué tipo, así que la aserción quedaría indefinida.
6. "sobre el HTML de PAGE". El pill sin-mocks prohíbe pruebas que solo comparan con un literal inline. No queda claro si PAGE es aceptable como fixture.

## DRY-RUN (hipotético, sin ejecutar)

- **Lecturas:** TaskDoc, ritual-execution, ritual-closeout, ambos pills, `control_check.py`, el archivo de test. El log de reproducción no está disponible.
- **Cambios previstos:** en `_found`, `except TimeoutError` con importación local desde `playwright.sync_api` y después `return locator.count() > 0`. Dos tests nuevos con Chromium sobre PAGE.
- **Dependencias:** extra `specir[playwright]`, Chromium en robocop2, helpers `new_project`, `documents`, `extract_frontend` y un store SLDB real en directorio temporal.
- **Validaciones futuras:** el comando de Validation (sujeto a la ambigüedad 3). Confirmar que los dos tests nuevos fallan con el código previo y pasan con el nuevo, y que los tres existentes pasan. Correr solo ese archivo, no la suite completa.

## FUTURO

- Un ejecutor produce el diff y el commit tras la validación.
- ritual-closeout actualiza el board y decide si enlazar átomos.
- Un humano debe resolver las ambigüedades 1 y 3 antes de ejecutar, porque cambian el resultado y el entorno.
