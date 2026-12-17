# Primer uso real: el spec de deskops (2026-12-17)

deskops escribió su spec con `DomainEntityDoc`, `StateDoc` y `PolicyDoc` (tarea C3, commit deskops `0f6deb0f0`: 13
entidades, 4 estados, 7 políticas). Lo que sigue salió de ahí y de pasar una copia por kimun-plugin-specir. Es entrada
de M4, salvo donde dice otra cosa.

## Lo que no cupo (lo reporta deskops)

1. **Clase y fin de vida de un documento.** Declaración, ejecución o generado, y cuándo se borra. Hoy es texto en la descripción.
2. **Entidades que no son filas.** Son documentos Markdown en git: no tienen tabla, y la regla las marca como no
   persistidas. Un archivo en git debería contar como persistencia.
3. **Transiciones desde cualquier estado.** "A closed, por superseded o resolved-by" quedó en texto.
4. **Qué exige una política.** Qué recibos pide para activarse, qué evidencia para cerrarse y quién la produce (un motor o
   una persona) quedó todo en `statement`.
5. **Políticas sin interfaz.** La regla `policy-reaches-the-interface` avisa de las 7, pero gobiernan tareas, no pantallas.

## Lo que falla en nuestro plugin

6. **El estado pierde su entidad.** Los 4 `StateDoc` declaran `entity`, pero `readers` no lo convierte en una relación:
   en el grafo quedan sueltos.
7. **Materialización no es contrato de aceptación.** `readers` lee los 398 `MaterializationContractDoc` de deskops como
   `AcceptanceContract`. Solo lo es el que una capacidad cita con `accepted_by`.

## Lo que se concluye

- 2, 3 y 4 calzan con lo ya decidido: SCXML para los ciclos de vida y ODRL para las políticas (permiso, deber, quién).
- 6 y 7 son errores del lector y no dependen de M2 ni M3: pueden arreglarse antes de M4.
