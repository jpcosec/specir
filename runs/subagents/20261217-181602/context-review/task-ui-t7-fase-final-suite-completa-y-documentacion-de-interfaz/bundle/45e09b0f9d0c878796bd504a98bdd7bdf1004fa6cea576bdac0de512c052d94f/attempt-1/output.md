## REFORMULACION

- **Propósito:** cerrar el piloto del modelo de interfaz (ui T7) con la suite completa en robocop2 y documentar en `skills/use-specir/SKILL.md` cinco usos de `specir.ux` y `specir.extract` desde otro repo.
- **Resultado:** suite completa en verde sobre el `main` integrado de robocop2, y una sección "Modelo de interfaz" con los cinco usos, cada ejemplo corrido antes de escribirse.
- **Repo:** specIR. Corrida en el checkout de robocop2, `/mnt/ssd/proyectos/SLDB_1/specir`.
- **Límites:** sin cambios en `src/` dentro de esta tarea. Los fallos de `src/` pasan a tareas nuevas que bloquean el cierre. No se saltan tests. No hay pills ni átomos ligados.

## AMBIGUEDADES

1. "correr el comando que está en la clave integrate.suite de desk/config.json": el input no contiene ese comando. Ejecutarlo obligaría a inventarlo.
2. "Cada ejemplo se corre antes de escribirlo", tomado de "su test en tests/ux o de tests/extract/test_openapi_extraction.py": esos archivos no se proveen. Escribir los ejemplos obligaría a inventar firmas, argumentos y datos.
3. "con git pull de main" y "sobre el main integrado": no se define qué integración ni qué remoto o rama. Obligaría a asumir el estado de referencia.
4. "Por cada excepción distinta (tipo y mensaje)": no se dice cómo deduplicar excepciones entre corridas. Obligaría a inventar un criterio.
5. "hasta que pase": no fija tope de iteraciones ni qué hacer si una causa no es arreglable. Obligaría a inventar un límite.
6. Cita "este computador no lo tiene" frente a "en robocop2": el input no confirma que la ruta `/mnt/ssd/...` exista en robocop2 ni que sea el mismo repo que el cwd actual (`/home/jp/...`). Obligaría a asumirlo.

## DRY-RUN

- **Lecturas:** el TaskDoc; `desk/config.json` (clave `integrate.suite`); `skills/use-specir/SKILL.md`; `docs/modelo/README.md`; `tests/ux/*`; `tests/extract/test_openapi_extraction.py`.
- **Cambios previstos:** una sección "Modelo de interfaz" en SKILL.md con cinco entradas (`build_matrix`/`build_enablement`, `build_lab`, `build_screen_tasks`, `check_contract`, `extract_openapi`), cada una con entrada, salida y ejemplo. Ningún cambio en `src/`.
- **Dependencias:** t2, t4, t5 y t6 cerradas antes de empezar.
- **Validaciones futuras:** cada ejemplo corrido antes de escribirse; `integrate.suite` en robocop2 tras el pull; por cada fallo distinto, una tarea nueva añadida a `depends_on`; repetir hasta verde; closeout con enlace a átomos si aplica (hoy ninguno).

## FUTURO

- Un humano debe definir el contenido de `integrate.suite` y confirmar la ruta y el estado de robocop2.
- Un humano debe aprobar o descartar las tareas nuevas que surjan de los fallos.
- Esta tarea no es un agregado ejecutable en bloque: sus hijos (las tareas de fallo) solo existirán tras la primera corrida. Quien orqueste debe decidir cómo se valida el conjunto final.
