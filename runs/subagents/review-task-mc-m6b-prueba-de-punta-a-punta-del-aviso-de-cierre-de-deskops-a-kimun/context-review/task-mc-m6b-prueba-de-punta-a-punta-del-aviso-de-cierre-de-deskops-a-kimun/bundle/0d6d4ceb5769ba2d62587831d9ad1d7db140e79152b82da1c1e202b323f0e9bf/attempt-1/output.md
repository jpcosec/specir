## REFORMULACION
- **Propósito:** comprobar de punta a punta que una tarea cerrada en deskops deja un aviso de cierre que specIR procesa con `specir closeout-notice`, y que kimun muestra `verified-at` y la evidencia de `capability-x`.
- **Resultado:** un archivo nuevo, `tests/test_closeout_notice_e2e.py`, que arma en `tmp_path` un desk de origen (deskops), un desk destino de specIR registrado con `deskops repo register`, y un proyecto kimun temporal. Cierra una tarea con `spec:capability-x` y afirma `spec_notice.ok`, la nota "cerrada: <task>" en el inbox, código 0 y los datos de `kimun declare read`.
- **Repo:** specir.
- **Límites:** no cambiar deskops ni `closeout_notice.py`. Si los dos lados no calzan, reportar la salida y la nota real.

## AMBIGUEDADES
1. "El revisor del ritual es lo único que no es real: se usa el mismo revisor falso… FAKE_PI". La pill exige "sin mocks ni datos fabricados". No se dice si FAKE_PI es una excepción. Obligaría a decidir si el doble es aceptable o a inventar un revisor real.
2. "Skip si falta deskops o kimun… nunca se fingen" frente a la pill: "el ejecutor se detiene y reporta el bloqueo". Skip de pytest y detención no son lo mismo. Obligaría a elegir uno.
3. "<name> es el que la nota trae en commit (repo-<name>:<sha>)". El nombre con que se registra el origen en `deskops repo register specir <ruta>` no está fijado. Obligaría a inventarlo.
4. "<sha del cierre>". No se indica si es el sha de `closeout commit --no-run` o el del commit del origen. Obligaría a inventar la fuente.
5. "specir closeout-notice <nota> --project <kimun>". No se dice si `--project` recibe una ruta o un nombre.
6. "la validación de ese test". No hay comando de validación para `tests/test_cap.py`. Obligaría a inventarlo.
7. "kimun/specir/spec.clj… como en tests/test_closeout_notice.py". El contenido exacto del spec no se da. Obligaría a inventar el texto.
8. "robando el armado… conftest.py". Esos archivos no están en el input, así que sus comandos exactos no son verificables.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** el TaskDoc; `tests/test_closeout_notice.py`; `tests/aceptacion_impl/test_aviso_spec_al_cerrar.py` y `conftest.py` de deskops; `tests/test_migrate.py` para el skip; la pill guardrail.
- **Cambios previstos:** crear `tests/test_closeout_notice_e2e.py`. Nada más.
- **Secuencia:** git init y `deskops init` en el origen, con commit semilla que incluye `tests/test_cap.py`; desk destino igual, registrado en el origen; proyecto kimun con `kimun/specir/spec.clj`; `deskops add task`; `review preflight` y `review bundle`; `dispose accepted`; `advance` dos veces; `closeout verify`; `closeout commit --no-run --format json`; leer el inbox del destino; `specir closeout-notice` desde el destino; `kimun declare read`.
- **Dependencias:** binarios `deskops`, `kimun` y `specir` reales, git y pytest.
- **Validación futura:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice_e2e.py`. Debe pasar con binarios reales o saltar explícitamente.

## FUTURO
- Decidir si FAKE_PI es compatible con el guardrail (decisión humana).
- Decidir entre skip y detención ante una dependencia ausente (decisión humana).
- Si la salida no calza entre deskops y specIR, el reporte se acuerda con deskops (decisión humana).
- Un ejecutor escribe el archivo de prueba y corre la validación.
