## REFORMULACION

- **Propósito:** que un elemento del spec tenga estado, se ancle al docstring que lo implementa y se sepa si sigue verificado.
- **Resultado:** en kimun-plugin-specir (onto, readers, views), una máquina de estados en SCXML, el anclaje al docstring, la verificación de lo no anclado, versiones y migraciones, y evidencia y desconocidos como elementos propios. Sin modelos nuevos en Python.
- **Repo:** specir (directorio de trabajo) y kimun-plugin-specir, con el binario de kimun en KIMUN_BIN.
- **Límites:** siete microtareas M1a–M1g en fases mc-f1 a mc-f5. M1a–M1c van en paralelo; M1d–M1g, en serie.

## AMBIGUEDADES

1. **Estados:** "Máquina de estados en SCXML". Solo aparecen "por implementar" e "implementado", sin lista de estados ni transiciones. Obligaría a inventar el SCXML.
2. **Verificado:** "se sabe si sigue verificado" y "cambiar su docstring le quita el verificado". No define si es un estado, un flag o una condición, ni qué comprueba.
3. **Anclaje:** "se ancla al docstring que lo implementa". No indica formato ni cómo se localiza el docstring.
4. **REA y blog:** "probar REA sobre el blog". Ni REA ni blog están definidos; habría que elegir el objetivo.
5. **KIMUN_BIN:** "con KIMUN_BIN del repo de kimun". No dice la ruta ni cómo obtenerla.
6. **Criterio de kimun:** "kimun pkg check --lean". No indica qué salida se considera aprobada.

## DRY-RUN

Es un **task.aggregate**, no ejecutable directamente. Sus hijos son M1a, M1b y M1c (mc-f1, en paralelo) y luego M1d, M1e, M1f y M1g (mc-f2 a mc-f5, en serie).

- **Lecturas:** el input no incluye el contenido de los hijos, así que no puedo verificar qué transfiere cada uno al siguiente.
- **Cambios previstos:** ediciones en onto, readers y views. Solo M1c edita la ontología, por lo que debe cerrarse antes de M1d.
- **Dependencias:** los siete hijos en depends_on; M1d–M1g editan las mismas superficies en serie.
- **Validaciones futuras:** al cierre de cada fase, validación de integración y revisión de pills. Al final, pytest de kimun-plugin-specir con KIMUN_BIN y `kimun pkg check --lean`.
- **Validación conjunta:** según Done When, un elemento pasa de "por implementar" a "implementado" solo si sus pruebas corren, y cambiar su docstring quita "verificado".

## FUTURO

- Definir la lista de estados y transiciones SCXML (probablemente lo produce M1c).
- Especificar el contrato de transferencia entre hijos, que no figura en este input.
- Decidir qué significan REA y blog, y si esa prueba va antes de M1a.
- Al cerrar mc-f5, redactar las micro de M2, M3 y M6 (decisión de planificación).
