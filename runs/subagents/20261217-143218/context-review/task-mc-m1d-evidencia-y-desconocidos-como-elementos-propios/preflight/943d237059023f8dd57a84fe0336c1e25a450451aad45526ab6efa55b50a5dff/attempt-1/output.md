REFORMULACION
- Propósito: que la evidencia y los desconocidos (Unknown) de un hecho sean elementos propios del grafo, con identidad, en lugar de campos de texto.
- Resultado: clases Evidence y Unknown bajo prov/Entity en packages/specir/onto; una relación que cita evidencia desde un elemento; prov/wasDerivedFrom para indicar de qué evidencia nace otra; un Unknown que indica sobre qué elemento recae y si está abierto o resuelto (resolver exige citar evidencia); una vista que lista los abiertos. Formas según las existentes en onto.clj.
- Repo: specir (contexto de trabajo), con cambios en packages/specir/onto, packages/specir/views y tests del plugin kimun-plugin-specir (repo hermano en ../../kimun-plugins/).
- Límites: no depende de REA ni migra los campos de texto existentes. Como lectura previa, docs/modelo/rea.md (M1a) define qué campos se toman.

AMBIGUEDADES
1. "Leer docs/modelo/rea.md (M1a): define qué campos se toman." No indica qué campos se toman ni cómo se mapean a Evidence/Unknown; obligaría a inventar el conjunto de campos y sus tipos.
2. "Las formas siguen el patrón de las que ya hay en onto.clj." No especifica cuáles son esas formas ni sus nombres; obligaría a inferir la estructura de clases y propiedades.
3. "Un elemento cita su evidencia con una relación propia." No da el nombre ni la cardinalidad de la relación; obligaría a inventarlos.
4. "Una vista lista los abiertos." No nombra la vista ni su formato; obligaría a elegirlos.
5. "resolverlo sin evidencia sale como violación." No define el mecanismo de violación (error de validación, check de pkg, test); obligaría a elegirlo.
6. "una materialización hacia el archivo de test del plugin." No indica qué archivo concreto ni qué significa materializar; obligaría a adivinar la ruta.
7. Validación: el comando citado "tests/test_plugin.py" y "tests/test_kimun_plugin_suite.py" aparecen ambos, sin indicar cuál es el archivo de evidencia de tests en "Done When" frente a "Validation"; obligaría a decidir cuál es el test a crear o modificar.

DRY-RUN (hipotético, sin ejecutar)
- Lecturas: docs/modelo/rea.md, docs/modelo/README.md, packages/specir/onto/onto.clj (formas existentes), tests del plugin en kimun-plugin-specir.
- Cambios previstos: añadir clases Evidence y Unknown bajo prov/Entity; añadir relación de cita desde elemento a evidencia; añadir prov/wasDerivedFrom entre evidencias; añadir propiedades de Unknown (sujeto, estado abierto/resuelto); añadir la vista de abiertos en packages/specir/views; añadir un test que compruebe listado, resolución con evidencia y violación sin evidencia.
- Dependencias: M1a (REA) debe estar completa; M1c (estado de elemento) como precondición.
- Validaciones futuras: pytest de tests/test_plugin.py con KIMUN_BIN; `kimun pkg check --lean`; pytest de tests/test_kimun_plugin_suite.py con PYTHONHASHSEED=0.

FUTURO
- Un humano debe decidir el conjunto de campos a tomar de REA (M1a) y la forma exacta de las relaciones.
- Otro nodo debe producir el commit en kimun-plugin-specir y su sha.
- Otro nodo debe ejecutar las validaciones y registrar la evidencia de tests.
