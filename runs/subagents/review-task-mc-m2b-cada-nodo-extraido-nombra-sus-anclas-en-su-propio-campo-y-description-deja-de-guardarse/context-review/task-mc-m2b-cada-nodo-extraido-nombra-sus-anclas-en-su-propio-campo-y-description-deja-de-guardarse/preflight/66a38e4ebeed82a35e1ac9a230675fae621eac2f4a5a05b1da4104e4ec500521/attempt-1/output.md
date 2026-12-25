**REFORMULACION**
- **Propósito:** que cada nodo extraído guarde sus anclas en el campo `anchors` de `SpecIRNodeDoc`, en vez de en el texto de `description`, y que `description` deje de escribirse en lo extraído (paso M2b tras M2a).
- **Resultado:** `anchors` poblado desde `Planned` (plan.py) y leído por impact.py, write.py y las pruebas. Con respaldo a `description` solo para stores viejos. `specir impact` sobre el blog da los mismos nodos.
- **Repo:** specir (`src/specir`, `tests/`).
- **Límites:** no toca los readers de kimun-plugin-specir, no saca lo extraído de git (M2c) ni modifica los nodos declarados por personas.

**AMBIGUEDADES**
1. "`nodes_for_files` hace lo mismo con su búsqueda por path:line": las anclas son solo nombres `anchor-<16 hex>`, sin path:line. Localizar nodos por path:line exigiría inventar una fuente de esa información.
2. "Done When: 'todos traen anchors'" frente a "test_essential_fields lo exime solo si su Planned no tiene hechos": no dice cuál condición manda.
3. La validación no incluye la suite completa, pero "Done When" exige que "La suite completa de specIR no tiene fallos nuevos". No se sabe qué suite es la de referencia.
4. "Su resultado actual en main es la línea base": no dice si `test_impact_reaches_work_documents.py` pasa o falla hoy, así que "fallos nuevos" no tiene comparación definida.
5. `tests/test_dependency_invariants.py` aparece en Validation, pero ni en Scope ni en Implementation Path. No se sabe qué debe cambiar allí, si algo.
6. "si las clases declaran __template__ con los campos": la condición no se resuelve; el input no dice si existe.
7. "depends_on: []" mientras "references" incluye M2a (8d433b65) y el Rationale la presenta como base. No queda claro si M2a es prerrequisito duro.
8. "anchor_refs(facts) y anchor_name": el encargo las usa como si existieran; no dice si hay que crearlas.

**DRY-RUN** (hipotético, sin ejecutar nada)
- **Lecturas:** domain.py, plan.py, write.py, impact.py, tests/extract/test_essential_fields.py, las pruebas de blog y frontend, y m2-lo-esencial.md.
- **Cambios previstos:** añadir `anchors` a `SpecIRNodeDoc`; `Planned` lo llena con `anchor_refs`; quitar `description` de ESENCIAL; impact.py y write.py leen `anchors` con respaldo a `description`; las expectativas de description pasan a anchors.
- **Dependencias:** M2a (8d433b65) aplicado y stores viejos conviviendo.
- **Validaciones futuras:** el comando `PYTHONHASHSEED=0 SLDB_NO_RESIDENT=1 python -m pytest` sobre los cuatro grupos, y la suite completa comparada con main al final.

**FUTURO**
- M2c regenera lo extraído y retira el respaldo a `description`.
- Un humano decide si una expectativa rota de `test_impact_reaches_work_documents.py` justifica detenerse, dado que el encargo prohíbe editarlo.
- Un humano decide si `depends_on` debe declarar M2a.
