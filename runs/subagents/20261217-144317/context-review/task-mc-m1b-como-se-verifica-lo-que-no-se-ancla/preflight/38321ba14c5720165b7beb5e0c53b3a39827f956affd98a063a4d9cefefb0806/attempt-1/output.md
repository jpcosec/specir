**REFORMULACION**
- **Propósito:** declarar, para cada clase de la ontología de specIR, cómo se verifica un elemento de esa clase.
- **Resultado:** una tabla en `docs/modelo/deskops.md` con una fila por clase de `packages/specir/onto/src/specir/onto.clj` (kimun-plugin-specir), más las filas de arquitectura, estilo, ADR y objetivo de negocio. Cada fila usa una forma (ancla, regla sobre el grafo, por sus partes o aceptación de una persona) con un ejemplo del blog. JP la revisa en Plannotator, puede cambiar filas o proponer una forma nueva, y se registra el recibo owner.
- **Repo:** specir. Origen de las clases: kimun-plugin-specir.
- **Límites:** solo la tabla. Implementar la verificación es M1f. Dependencia declarada: `task-mc-m0-cerrar-lo-abierto`.

**AMBIGUEDADES**
1. «más las cuatro que vienen y no se anclan»: no indica si esas cuatro ya están en `onto.clj` o son filas añadidas. Sin eso no se sabe cómo contarlas para «ninguna clase queda sin fila».
2. «un ejemplo real del blog»: no dice qué blog ni dónde está.
3. «de kimun-plugin-specir»: no aclara si ese repo es accesible desde specir ni cuál es su ruta local.
4. «registrar el recibo owner»: no define formato ni destino.
5. «Plannotator» y «JP aceptó»: no dice cómo se invoca la revisión ni qué cuenta como aceptación.
6. «depends_on: task-mc-m0-cerrar-lo-abierto»: no dice si M0 debe estar cerrado antes de empezar.
7. «su forma de verificarse»: no define las columnas de la tabla.

**DRY-RUN** (hipotético, sin ejecutar)
- **Lecturas:** lista de clases en `onto.clj`; `docs/modelo/deskops.md`; `desk/drawer/plans/modelo-coherente/README.md` y `docs/modelo/README.md` como referencia; fuente del ejemplo del blog (por confirmar).
- **Cambios previstos:** una sección nueva en `deskops.md` con columnas clase | forma | ejemplo. Una fila por clase más las cuatro fijas.
- **Dependencias:** M0 cerrado; acceso al repo kimun-plugin-specir; revisión de JP.
- **Validaciones futuras:** filas = clases de `onto.clj` + 4; cada fila tiene una forma válida; ninguna clase sin fila; JP acepta la versión final.

**FUTURO**
- JP decide si acepta la tabla, cambia filas o añade una forma nueva.
- JP o el proceso registra el recibo owner.
- Otro nodo implementa la verificación en M1f.
- Si no se resuelve en el encargo, JP elige el ejemplo del blog.
