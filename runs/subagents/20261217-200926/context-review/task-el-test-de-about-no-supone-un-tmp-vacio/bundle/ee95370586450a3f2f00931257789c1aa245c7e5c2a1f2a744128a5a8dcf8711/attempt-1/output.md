**REFORMULACION**
- **Propósito:** que `test_about_names_the_commands_of_specir_and_sldb` pase con o sin un store `.sldb` por encima de su `tmp_path`. Hoy falla (T7) porque en robocop2 otro programa dejó un store en `/tmp`.
- **Resultado:** el assert deja de suponer que no hay store. Compara la salida de `about` con `find_spec_store(tmp_path)` o con el texto "no .sldb store above".
- **Repo:** specIR, archivo `tests/visual/test_cli.py`.
- **Límites:** no borrar el store de `/tmp`, no cambiar el comando `about`, no tocar otros tests.

**AMBIGUEDADES**
1. "importada de sldb.api dentro del test como hace about en src/specir/cli.py": `cli.py` no está en el input, así que no puedo confirmar ese import ni la firma de `find_spec_store`. Obligaría a suponer que devuelve una ruta o `None`.
2. "(str(store) if store else ...) in r.output": el input no dice si `about` imprime la raíz del store o la carpeta `.sldb`. El otro test espera `tmp_path / '.sldb'`. Obligaría a inventar la forma de comparar.
3. "crear una carpeta vacía": no dice dónde ni con qué nombre. Obligaría a inventar la ruta.
4. "python -m pytest -q": no indica intérprete. La pill de pruebas pide el Python de anaconda con `PYTHONHASHSEED=0`. Obligaría a elegirlo.
5. "Fuera: borrar el store de /tmp" junto con "el test pasa ... sin store por encima": el input no dice cómo reproducir la ausencia de store en un entorno que ya tiene uno.
6. "La salida está en runs/repro/ui-t7-store-en-tmp.log": ese log no está en el input.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** el TaskDoc, `tests/visual/test_cli.py`, `src/specir/cli.py` (el `about`), la firma de `sldb.api.find_spec_store` y el log de `runs/repro/`.
- **Cambios previstos:** en el test, importar `find_spec_store` dentro de la función y sustituir la línea del assert por la comparación indicada. Nada más.
- **Dependencias:** el binario `sldb` junto a `sys.executable`, `sldb.api` disponible y `click` con pytest.
- **Validaciones futuras:** (a) `python -m pytest -q tests/visual/test_cli.py -k about`; (b) lo mismo con `--basetemp` dentro de una carpeta con store creada por `sldb stores init --path`. El Done When exige verde en ambos casos.

**FUTURO**
- Un humano decide cómo cubrir el caso sin store si el entorno de validación ya tiene uno en `/tmp`.
- Un humano confirma la forma de la comparación si `cli.py` la define de otro modo.
- Cierre con `ritual-closeout`: validación, tablero y commit.
