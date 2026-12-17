## REFORMULACION

- **Propósito:** documentar qué campos tienen una evidencia y un desconocido en REA, y cuáles toma specIR.
- **Resultado:** `docs/modelo/rea.md` con un ejemplo real de evidencia y otro de desconocido, cada uno con el comando que lo produjo. Para cada campo: su significado, el término PROV-O correspondiente y si specIR lo toma.
- **Repo:** specIR (`/home/jp/proyectos/SLDB_1/specir`). REA es un repo externo.
- **Límites:** no declarar clases de ontología (eso es M1d) ni depender de REA. Si REA no puede analizar el fixture, se reporta el error y se termina sin inventar salida.

## AMBIGUEDADES

1. "Ubicar el frontend del blog en tests/fixtures": no dice qué archivo o directorio concreto es el frontend, así que el ejecutor tendría que elegirlo.
2. "Un documento que dice, con salida real": conflicta con "se conoce por su documentación y su lista de herramientas, no por haberlo corrido". No está claro si el resultado debe ser salida real o documentación.
3. "Cada uno con el comando que lo produjo": no define el formato (llamada MCP o comando de CLI) ni los argumentos.
4. "Si specIR lo toma": no hay criterio para decidirlo, así que habría que inventarlo.
5. "Con qué término de PROV-O corresponde": no indica cómo mapear campos de REA a PROV-O ni qué fuente usar si no hay correspondencia directa.
6. "Registrar un desconocido (record_unknown)": no dice dónde se guarda ni si modifica estado en REA, lo que afectaría a la regla de cambios en otros repos.
7. "Fuera: depender de REA" frente a "Con las herramientas MCP de REA": no queda claro si usar REA como herramienta está permitido.
8. "M1d puede escribir sus clases leyendo solo ese documento": no hay una condición verificable para dar esto por cumplido.

## DRY-RUN

Hipotético, sin ejecutar:

1. Leer `docs/modelo/README.md` y `desk/drawer/plans/modelo-coherente/README.md`.
2. Localizar el frontend del blog en `tests/fixtures` (ver ambigüedad 1).
3. Con herramientas MCP de REA: analizar el bundle, llamar a `record_unknown`, listar desconocidos y exportar el paquete de evidencia.
4. Para cada campo obtenido, escribir significado, término PROV-O y decisión de specIR en `docs/modelo/rea.md`.
5. Validar: que el documento contenga un ejemplo de evidencia y otro de desconocido, cada uno con su comando.

**Dependencias:** `task-mc-m0-cerrar-lo-abierto` debe estar cerrada. Acceso operativo a REA.

**Validación futura:** revisar que el ejemplo sea salida real y que M1d pueda leer el documento sin más contexto.

## FUTURO

- Decidir si la tarea acepta documentación en lugar de salida real (ambigüedad 2).
- Decidir el criterio de "specIR lo toma" y la tabla de mapeo a PROV-O.
- Decidir si registrar desconocidos en REA está permitido, y pedirlo por su desk si hace falta.
- Confirmar que M0 está cerrada antes de ejecutar.
