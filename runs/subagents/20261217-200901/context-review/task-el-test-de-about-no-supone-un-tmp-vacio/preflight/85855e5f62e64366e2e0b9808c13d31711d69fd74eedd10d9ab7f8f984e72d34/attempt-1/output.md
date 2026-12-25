## REFORMULACION

- **Propósito:** que `test_about_names_the_commands_of_specir_and_sldb` deje de depender de si hay un store `.sldb` por encima de su carpeta temporal. Hoy falla en robocop2 porque otro programa dejó uno en `/tmp/.sldb`.
- **Resultado:** el test pasa con y sin store por encima de `tmp_path`.
- **Repo:** specir, con cambio acotado a `tests/visual/test_cli.py`.
- **Límites:** no borrar el store de `/tmp` y no cambiar el comando `about`.

## AMBIGUEDADES

1. **Firma de `find_spec_store`:** "store = find_spec_store(tmp_path), importada de sldb.api dentro del test como hace about en src/specir/cli.py". Obligaría a suponer la firma y el comportamiento de la función, y a confirmar el import en `cli.py`, que no se aporta.
2. **Formato del texto esperado:** "assert (str(store) if store else f"no .sldb store above {tmp_path}") in r.output". No se indica si la ruta se compara resuelta, con symlinks o con separadores propios de la plataforma.
3. **Sintaxis de preparación:** "inicializarle un store con sldb stores init --path CARPETA". No se verifica que ese subcomando y flag existan; habría que asumirlos.
4. **Carpeta del caso con store:** "el mismo comando con --basetemp dentro de una carpeta que tiene un store". No dice qué carpeta usar ni dónde crearla.
5. **Evidencia del fallo:** "La salida está en runs/repro/ui-t7-store-en-tmp.log". El log no está en el input, así que el fallo no se puede confirmar ni comparar.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** `tests/visual/test_cli.py` (el test y su aserción), `src/specir/cli.py` (cómo `about` importa `find_spec_store`) y `runs/repro/ui-t7-store-en-tmp.log`.
- **Cambios previstos:** en el test, importar `find_spec_store` desde `sldb.api`, calcular `store` con `tmp_path` y sustituir la aserción por la forma condicional. Nada más.
- **Dependencias:** paquete `sldb` con `sldb.api.find_spec_store`, y `pytest`.
- **Validaciones futuras:**
  - `python -m pytest -q tests/visual/test_cli.py -k about` sin store por encima.
  - Mismo comando con `--basetemp` dentro de una carpeta con store creado por `sldb stores init`.
  - Ambos casos deben pasar.

## FUTURO

- Un ejecutor debe confirmar la firma real de `find_spec_store` y el formato de salida antes de editar.
- Un humano debe decidir si el store ajeno de `/tmp` se limpia. Está fuera de alcance de esta tarea.
