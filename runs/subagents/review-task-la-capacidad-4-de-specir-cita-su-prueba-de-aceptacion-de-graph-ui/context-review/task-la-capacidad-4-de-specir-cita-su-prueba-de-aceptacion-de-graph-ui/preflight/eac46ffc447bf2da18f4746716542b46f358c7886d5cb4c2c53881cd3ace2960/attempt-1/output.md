## REFORMULACION
- **Propósito:** que `deskops doctor` deje de marcar la capacidad 4 en `rule-specir-capability-has-an-acceptance-test`, citando la prueba de aceptación que escribió graph_ui.
- **Resultado:** una materialización en `specir/capabilities` y un RelationDoc `accepted_by` en `specir/edges`, creados con `sldb docs create --store .sldb` y `SLDB_NO_RESIDENT=1`. La prueba `tests/e2e_acceptance_annotate.py` de graph_ui debe pasar y la segunda validación no debe listar ninguna capacidad.
- **Repo:** `specir` (`/home/jp/proyectos/SLDB_1/specir`). La prueba vive en `graph_ui`.
- **Límites:** no se modifica la prueba de graph_ui ni se trata la capacidad 5.

## AMBIGUEDADES
1. "Igual que la capacidad 1: … son el modelo, campo por campo" (Implementation Path). Los archivos de capacidad 1 no están en el input. Obligaría a inferir campos adicionales del RelationDoc (estado, tags, cabecera).
2. "Correr la prueba en graph_ui; si falla, detenerse y reportarlo" (Implementation Path, paso 0). No se indica a quién ni en qué formato se reporta el fallo.
3. "la segunda validación no imprime nada" (Done When). El input no describe la salida de `deskops doctor`. Obligaría a suponer que una salida vacía significa éxito, aunque el comando haya fallado en silencio o el formato haya cambiado.
4. "creados con sldb docs create --store .sldb y SLDB_NO_RESIDENT=1" (Scope). No se dan los argumentos concretos de creación (tipo, id, campos) para el nodo ni para el RelationDoc. Obligaría a inventar la sintaxis.
5. "references: … 88c42d3e" (frontmatter). El id no tiene explicación en el input. No bloquea la ejecución, pero no se puede verificar.

## DRY-RUN (hipotético, sin ejecutar)
- **Lecturas:** la tarea; los dos archivos de capacidad 1 tomados como modelo; el CapabilityDoc `capacidad-4-anotar-un-diagrama-o-un-nodo` en specir; `graph_ui/tests/e2e_acceptance_annotate.py`.
- **Cambios previstos:** crear `specir/capabilities/materialization-capacidad-4-anotar-un-diagrama-o-un-nodo.md` y `specir/edges/capacidad-4-anotar-un-diagrama-o-un-nodo-accepted-by.md`. No tocar otros archivos.
- **Orden:** (0) pytest en graph_ui; si falla, parar y reportar. (1) crear la materialización. (2) crear el RelationDoc con `attributes` = `{"origen": "declarado", "verificacion": "sin_verificar"}`. (3) correr `deskops doctor` y el grep.
- **Dependencias:** CLI `sldb`, `deskops`, `pytest`, graph_ui en su ruta, store `.sldb` en specir.
- **Validaciones futuras:** pytest con código de salida 0; grep sin salida; y comprobar que los dos archivos existen con los campos pedidos.

## FUTURO
- El nodo `ritual-execution` ejecutará los pasos. No es ambigüedad.
- Un humano decide cómo tratar un fallo de graph_ui (corregir allí o reabrir la tarea).
- Un humano decide cuándo pasar el `status` a cerrado tras validar.
- La capacidad 5 requiere otra tarea.
