## REFORMULACION

- **Propósito:** que specIR cite la prueba de aceptación de graph_ui para la capacidad 5 (editar desde el diagrama), igual que ya lo hacen las capacidades 1, 2, 3 y 6.
- **Resultado:** `deskops doctor` deja de marcar la capacidad 5 en `rule-specir-capability-has-an-acceptance-test`. Solo queda marcada la capacidad 4.
- **Repo:** `specir` (`/home/jp/proyectos/SLDB_1/specir`). La prueba vive en `graph_ui`, fuera de este repo.
- **Límites:** crear una materialización en `specir/capabilities` y un RelationDoc en `specir/edges`. Fuera del alcance: la prueba de graph_ui y la capacidad 4.

## AMBIGUEDADES

1. **Modelo "campo por campo" no incluido.** Dice: "Igual que la capacidad 1: … son el modelo, campo por campo." Los archivos de la capacidad 1 no están en el input, así que no puedo verificar campos que no estén ya listados en el TaskDoc.
2. **Atoms vacíos frente a source_atoms.** El TaskDoc declara `atoms: []` y `pills: []`, pero la materialización usa `source_atoms [CapabilityDoc:capacidad-5-editar-desde-el-diagrama]`. Habría que inventar si ese atom debe ligarse al TaskDoc.
3. **Verificación contradictoria.** El Rationale dice "Pasa: 2 passed el 2026-12-18", pero el RelationDoc fija `"verificacion": "sin_verificar"`. No se indica si debe cambiar tras correr la prueba.
4. **Formato de salida de doctor sin muestra.** La validación usa `grep -o` con un patrón que asume una forma concreta de salida (`…}…capacidad-N`). El input no muestra esa salida, así que no sé si el patrón la captura.
5. **Estado de la capacidad 4.** "Solo queda la 4" asume que doctor marca hoy exactamente 4 y 5. No hay salida de doctor en el input para confirmarlo.

## DRY-RUN

Sin ejecutar nada. Un ejecutor futuro haría esto:

- **Lecturas:** el TaskDoc; el archivo `tests/e2e_acceptance_edit_from_diagram.py` de graph_ui; las dos piezas de la capacidad 1 como modelo.
- **Validación previa (paso 0):** correr `python -m pytest -q tests/e2e_acceptance_edit_from_diagram.py` en graph_ui. Si falla, parar y reportar.
- **Cambios previstos:**
  - Crear `specir/capabilities/materialization-capacidad-5-editar-desde-el-diagrama.md` con `sldb docs create --store .sldb` y `SLDB_NO_RESIDENT=1`.
  - Crear `specir/edges/capacidad-5-editar-desde-el-diagrama-accepted-by.md` con el mismo método y los atributos JSON indicados.
- **Dependencias:** `sldb`, `deskops`, `pytest` y el checkout de graph_ui disponibles.
- **Validaciones futuras:** el pytest de graph_ui y el pipeline de `deskops doctor` filtrado a `capacidad-[0-9]`, que debe devolver solo `capacidad-4`.

## FUTURO

- Decidir si `verificacion` pasa de `sin_verificar` a un valor verificado tras la prueba (ambigüedad 3).
- Decidir si se liga el atom `CapabilityDoc:capacidad-5…` al TaskDoc (ambigüedad 2).
- Hacer el commit y cerrar la tarea (ritual de cierre), decisión de un humano.
- La capacidad 4 y su prueba de aceptación son otra tarea.
