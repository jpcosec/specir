## REFORMULACION
- **Propósito:** comprobar de punta a punta que el aviso de cierre que deskops escribe al cerrar una tarea con `spec:capability-x` lo procesa `specir closeout-notice` y termina en kimun.
- **Resultado:** `tests/test_closeout_notice_e2e.py` (nuevo). Con CLIs reales en `tmp_path`, cierra la tarea, procesa la nota y afirma exit 0, `verified-at` de `capability-x` y evidencia `dcterms/identifier <name>:tests/test_cap.py@<sha>`.
- **Repo:** specir. Solo se crea el test.
- **Límites:** no cambiar deskops ni `closeout_notice.py`. El revisor ritual es falso (FAKE_PI). Skip si faltan deskops o kimun. Ante un desajuste, reportar salida y nota real.

## AMBIGUEDADES
1. «la nota que deskops deja en el inbox de un desk temporal de specIR»: no dice la ruta del inbox ni el nombre del archivo. Obligaría a inventar dónde buscarla.
2. «un ejecutable pi/claude en PATH»: no indica cuál de los dos nombres usar.
3. «<name> es el que la nota trae en commit (repo-<name>:<sha>)» y «--repo <name>=<origen>»: el nombre del repo origen no está definido. Obligaría a inventarlo.
4. «Se afirma spec_notice.ok true»: no dice en qué salida o campo aparece `spec_notice`. Obligaría a suponer la estructura del JSON.
5. «<sha del cierre>»: con `closeout commit --no-run` no queda claro de dónde sale ese sha. Obligaría a inventar la fuente.
6. «si algo no calza ... se reporta» frente a «Pasa la validación»: no define si un desajuste deja la tarea en fallo o en pendiente.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** en deskops, `tests/aceptacion_impl/test_aviso_spec_al_cerrar.py` y su `conftest.py` (FAKE_PI, `_specir_desk`, `_close`). En specir, `tests/test_closeout_notice.py` (fixture kimun con `spec.clj`) y `tests/test_migrate.py` (patrón de skip).
- **Cambios previstos:** crear `tests/test_closeout_notice_e2e.py`. Armar desk origen y destino en `tmp_path`, registrar con `deskops repo register`, crear el proyecto kimun temporal, correr add task → review → dispose → advance ×2 → closeout verify/commit, luego `specir closeout-notice` desde el destino y las tres afirmaciones.
- **Dependencias:** git, deskops y kimun en PATH (skip si faltan) y el fake pi/claude en PATH.
- **Validaciones futuras:** `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 KIMUN_NO_RESIDENT=1 python -m pytest -q tests/test_closeout_notice_e2e.py`, más `kimun declare read` mostrando `verified-at` y la evidencia.

## FUTURO
- Un humano o el nodo de planificación fija el nombre del repo origen y la fuente del sha de cierre.
- deskops fija el contrato de ruta del inbox.
- Un humano elige pi o claude para FAKE_PI.
- Si hay desajuste entre ambos lados, un humano decide si se reporta a deskops y se acuerda el cambio.
