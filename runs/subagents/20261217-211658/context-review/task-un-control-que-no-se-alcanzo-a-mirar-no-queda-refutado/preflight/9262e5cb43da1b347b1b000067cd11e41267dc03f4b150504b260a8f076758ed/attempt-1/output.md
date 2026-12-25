## REFORMULACION

- **Propósito:** Evitar que `_found` en `src/specir/extract/control_check.py` escriba "refutado" cuando la página tarda o el navegador falla, aunque el control exista.
- **Resultado:** "refutado" solo se escribe si la página se miró y el control no está. Un timeout se resuelve con una última consulta de `locator.count() > 0`. Otras excepciones se propagan.
- **Repo:** `specir` (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** No tocar `check_controls`, los modelos ni `timeout_ms` de los tests. Las pruebas se corren en robocop2, que tiene Chromium.

## AMBIGUEDADES

1. **Import de Playwright:** El input dice "importada dentro de la función, porque Playwright es un extra opcional", pero no indica si un `ImportError` debe propagarse o manejarse. Para decidirlo habría que inventar el comportamiento sin extra instalado.
2. **Helper `evaluate_page`:** Los tests usan `evaluate_page`, pero el input nunca lo define ni dice si envuelve `_found`. Habría que inventar su firma y su relación con `_found`.
3. **Constante `PAGE`:** Dice "sobre el HTML de PAGE", sin indicar si ya existe en el archivo de tests o si debe crearse. Habría que inventar su contenido.
4. **Afirmación sobre `check_controls`:** Dice "no hay que cambiarla" porque no escribe nada si una excepción sube. El input no muestra su código, así que esto no se puede verificar. Habría que suponer que no captura excepciones.
5. **Directorio de ejecución:** El comando usa `../.venv/bin/python` desde un directorio que no se indica. Habría que suponer la ubicación del venv.

## DRY-RUN

- **Lecturas:** `_found` y `check_controls` en `control_check.py`; el archivo de tests; `runs/repro/ui-t7-control-refutado.log`.
- **Cambios previstos:**
  - En `_found`, capturar solo `TimeoutError` de `playwright.sync_api`, importada dentro de la función.
  - Ante timeout, devolver `locator.count() > 0`.
  - Dejar subir cualquier otra excepción.
  - Agregar dos tests: uno que encuentra `publish-button` y no `ghost` con `timeout_ms=0.01`, y otro que verifica que una página cerrada lance excepción.
- **Dependencias:** Playwright con Chromium en robocop2 y el venv del repo.
- **Validaciones futuras:** Ejecutar el pytest indicado. Los dos tests nuevos deben fallar con el código anterior y pasar con el nuevo. Los tres tests existentes deben seguir pasando.

## FUTURO

- Un ejecutor aplicará los cambios y reportará la salida de pytest en robocop2.
- Un humano decidirá si el `ImportError` debe propagarse o tratarse como un caso de extra no instalado.
