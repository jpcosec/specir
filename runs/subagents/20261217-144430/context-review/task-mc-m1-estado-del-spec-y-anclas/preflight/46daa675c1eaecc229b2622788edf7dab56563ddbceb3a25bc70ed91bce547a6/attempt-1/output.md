REFORMULACION
- Propósito: que un elemento del spec tenga estado, se ancle al docstring que lo implementa y se sepa si sigue verificado.
- Resultado: la tarea es un agregado (task.aggregate) sin trabajo propio; se cumple mediante sus siete micro M1a a M1g, que definen estados, anclas, evidencia y versiones. Fuera de alcance: modelos nuevos en el specIR de Python.
- Repo: kimun-plugins/kimun-plugin-specir (validaciones), con cambios en la ontología vía M1c.
- Límites: cinco fases del Board (mc-f1 a mc-f5). M1a, M1b y M1c en paralelo; luego M1d, M1e, M1f y M1g en serie. Cada fase cierra con validación de integración y revisión de pills. Al cerrar mc-f5 se redactan las micro de M2, M3 y M6.

AMBIGUEDADES
1. "Agregado: no tiene trabajo propio, lo cumplen sus siete micro M1a a M1g" — el input no dice qué produce cada micro en concreto ni cómo se transfiere el resultado de una a la siguiente; un ejecutor tendría que inventar esa cadena de entregas.
2. "Cada fase se cierra con su validación de integración" — el input no define qué comprueba esa validación de integración; habría que inventar los criterios.
3. "Al cerrar mc-f5 se redactan completas las micro de M2, M3 y M6" — no indica quién las redacta ni con qué contenido; no hay acceptance para esas micro.
4. "Un elemento pasa de por implementar a implementado solo si sus pruebas corren" — no define qué significa "pruebas corren" (comando concreto, subconjunto, resultado esperado) ni cómo se relaciona con la validación de pytest.
5. "cambiar su docstring le quita el verificado" — no indica el mecanismo de detección (hash, comparación, campo) ni qué se hace con el estado tras el cambio.

DRY-RUN
Hipotético, sin ejecutar:
- Lecturas: el documento de la tarea y las siete micro M1a–M1g; ontología del specIR; código y docstrings de los elementos afectados.
- Cambios previstos: M1c edita la ontología (estados); M1d–M1g editan la ontología en serie; cada micro añade su parte de estados, anclas, evidencia y versiones.
- Dependencias: M1a, M1b y M1c en mc-f1; luego M1d→M1e→M1f→M1g. Las micro dependen de la ontología resultante de la anterior.
- Validaciones futuras: `pytest -q tests` en kimun-plugin-specir con KIMUN_BIN apuntando al binario; `KIMUN_NO_RESIDENT=1 kimun pkg check --lean` debe responder ok con cero findings; validación de integración y revisión de pills al cierre de cada fase.

FUTURO
- Redacción de las micro de M2, M3 y M6 tras cerrar mc-f5 (lo produce otro nodo o decide un humano).
- Decisión sobre los criterios de la validación de integración por fase.
- Ejecución real de los cambios en la ontología y del código (trabajo de los nodos micro).
