## REFORMULACION

- **Propósito:** cerrar el piloto del modelo de interfaz (T1 a T7) documentando en `skills/use-specir/SKILL.md` cinco usos de specir desde otro repo y comprobando que la suite completa pase.
- **Resultado:** `SKILL.md` explica, para matriz, ficha del lab, tareas de pantalla, contrato de datos de demo y extracción desde OpenAPI, el comando o función, qué recibe y qué entrega. La suite `python -m pytest -q -n 4 tests` pasa en robocop2 sobre el main integrado.
- **Repo:** specir. Rama `ui-model` subida pero sin integrar a main. Entorno de ejecución: robocop2, con specir instalado en su `.venv`.
- **Límites:** no cambiar `src/`. No saltarse tests. Si algo falla, abrir una tarea por causa.

## AMBIGUEDADES

1. "pendiente: comandos en la CLI para matriz, ficha, tareas, contrato y OpenAPI; docs y skills/use-specir". No dice si esos comandos existen. Documentarlos obligaría a inventar nombres, argumentos y salidas.
2. "el comando de integrate.suite de desk/config.json". El contenido de ese archivo no aparece en el input, así que el comando exacto es desconocido.
3. "rebase sobre main, squash y cierre de T1-T7" frente a "sobre el main integrado". No está claro si la integración de `ui-model` en main forma parte de este encargo o es precondición.
4. "pendiente: actualizar las aserciones de tests/test_package_declaration.py, tests/test_install.py y tests/models/test_screens_and_navigation.py". Esto no aparece en Scope ni en Implementation Path, que solo mencionan `SKILL.md` y la corrida. No se sabe si estas actualizaciones están dentro del encargo.
5. "Si algo falla, abrir una tarea por causa". No dice qué criterio separa una causa de otra.
6. "aquí fallan 42 por el ambiente". Tampoco queda claro si la validación se ejecuta en robocop2 o en este equipo, porque el comando de Validation no indica el host.

## DRY-RUN

- **Lecturas previstas:** `desk/config.json` (clave `integrate.suite`), `skills/use-specir/SKILL.md`, la CLI en `src/` para confirmar comandos y firmas, y los tests citados.
- **Cambios previstos:** editar `SKILL.md` con cinco entradas (comando o función, entrada, salida). No se modifica `src/`.
- **Dependencias:** T2, T4, T5 y T6 resueltas; comandos CLI existentes; Chrome y `.venv` con specir en robocop2; `ui-model` integrada en main.
- **Validaciones futuras:** `python -m pytest -q -n 4 tests` con código de salida 0 en robocop2; revisión de que `SKILL.md` contenga las cinco entradas.

## FUTURO

- Decidir si la integración de `ui-model` en main se hace dentro de esta tarea o antes (lo decide un humano).
- Decidir si las actualizaciones de aserciones de tests se incluyen aquí o pasan a otra tarea.
- Implementar los comandos CLI pendientes, si no existen (lo produce otro nodo).
- Definir el criterio para abrir tareas por causa de fallo (lo decide un humano).
