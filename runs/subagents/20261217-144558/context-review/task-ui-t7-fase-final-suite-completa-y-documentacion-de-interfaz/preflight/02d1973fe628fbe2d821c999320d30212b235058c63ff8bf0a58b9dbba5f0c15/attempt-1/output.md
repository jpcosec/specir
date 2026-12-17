## REFORMULACION

- **Propósito:** cerrar el piloto del modelo de interfaz (T1-T7) demostrando que la suite completa pasa en robocop2, que tiene Chrome.
- **Resultado:** la suite completa pasa en robocop2 sobre main integrado, y `skills/use-specir/SKILL.md` explica cinco usos del modelo de interfaz desde otro repo.
- **Repo:** specir (`/home/jp/proyectos/SLDB_1/specir`).
- **Límites:** solo SKILL.md y la corrida de la suite. No se cambia `src/`. No se saltan tests.

## AMBIGUEDADES

1. "con el comando integrate.suite de desk/config.json": el contenido de ese comando no aparece en el input, así que el ejecutor tendría que inventar qué corre.
2. "en robocop2, con main integrado": las referencias dicen "rama ui-model (subida, sin integrar a main)" y "pendiente: suite completa, rebase sobre main, squash y cierre de T1-T7". No queda claro si integrar la rama es parte de esta tarea.
3. "pendiente: actualizar las aserciones de tests/test_package_declaration.py, tests/test_install.py y tests/models/test_screens_and_navigation.py": figura en referencias pero no en Scope ni en Implementation Path. Hay que decidir si entra o no.
4. "pendiente: comandos en la CLI para matriz, ficha, tareas, contrato y OpenAPI": Scope dice "Fuera: cambiar src/" y el paso 1 solo pide documentar que no hay CLI. Esto contradice la referencia.
5. "una sección de modelo de interfaz que explique cinco usos": el paso 1 enumera seis funciones o fuentes (build_matrix, build_enablement, build_lab, build_screen_tasks, check_contract, extracción OpenAPI). No está claro si matrix y enablement cuentan como uno.
6. "tests que fallan por la misma excepción van en una": no se define cómo se identifica la "misma excepción" ni el formato de cada tarea nueva.
7. "un ejemplo": no se indica qué datos usar ni de dónde salen.

## DRY-RUN

Hipotético, sin ejecutar nada:

- **Lecturas:** `skills/use-specir/SKILL.md`, `src/specir/ux/matrix.py`, `lab.py`, `screen_tasks.py`, `contract.py`, `src/specir/extract`, `desk/config.json`.
- **Cambios previstos:** una sección nueva en SKILL.md con, para cada uso, entrada, salida y ejemplo. Después, por cada test fallido, una tarea nueva con su salida agrupada por excepción.
- **Dependencias:** T2, T4, T5 y T6 cerradas. Main con la rama ui-model integrada. Acceso a robocop2 con Chrome.
- **Validaciones futuras:** ejecutar `integrate.suite` en robocop2 y confirmar que pasa. Revisar que SKILL.md cubra los cinco usos.

## FUTURO

- Decidir si la rama ui-model se integra a main, con rebase, squash y cierre de T1-T7.
- Decidir si se actualizan las aserciones de los tres tests pendientes.
- Decidir si se agregan comandos de CLI para matriz, ficha, tareas, contrato y OpenAPI.
- Definir el contenido de `integrate.suite`.
- Crear las tareas de corrección por cada fallo, si la suite falla en robocop2.
