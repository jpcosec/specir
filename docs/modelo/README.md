# Un modelo coherente del software: aspectos, estándares y cómo encajan (2026-12-17)

Retoma lo que se definió en noviembre y quedó a medio camino
([`fundamentos_modelado_semantico_mcp.md`](../../fundamentos_modelado_semantico_mcp.md),
[`Plan_IR.md`](../../Plan_IR.md), [`full_conversation.md`](../../full_conversation.md)) y lo amplía más allá de
la interfaz, como pidió JP el 2026-12-17: arquitectura, testeo, linting, ETL y conocimiento de negocio.

## 1. De qué se parte (ya decidido)

| Decisión | Dónde |
|---|---|
| specIR es la representación intermedia semántica del software: un grafo tipado y operable del sistema completo, y los diagramas son proyecciones de ese grafo. | Fundamentos §2, §10 |
| OMG es la referencia conceptual de los metamodelos, no una dependencia: se toma un subconjunto por necesidad verificada. | Fundamentos §5; `Plan_IR.md` §4 |
| Ontología primero, documento como proyección, con estándares W3C: clases en RDFS/OWL, conformidad en SHACL, jerarquías en SKOS, procedencia en PROV-O, anclas en Web Annotation. No se inventa vocabulario donde W3C ya lo tiene. | sldb `docs/architecture/semantic-model-design.md` (JP, 2026-12-14) |
| El conocimiento de proceso son pills, de deskops. Lo que en deskops era un átomo es en specIR un nodo del grafo con su clase propia (decisión, política, restricción…). specIR declara si el sistema cumple su spec, no cómo trabajar. | JP, 2026-12-17 ([deskops.md](deskops.md)) |
| Un elemento se declara "por implementar" y pasa a "implementado" cuando deskops avisa que cerró la tarea y specIR comprueba documentos y pruebas, y lo ancla. | JP, 2026-12-17 ([deskops.md](deskops.md)) |
| **El spec no repite el código.** El código se autodocumenta (docstrings, tipos, tests); el spec declara lo que está más arriba y se ancla a los docstrings que lo implementan. | JP, 2026-12-17 |
| De las herramientas externas se roba lo bueno (contratos y formatos); no se depende de ellas ni se las imita. Todo termina en kimun. | JP, 2026-12-17 |
| **Todo specIR vive en kimun.** Ahí están las clases, las reglas, las anclas, los estados y los documentos nuevos del spec. Los stores de sldb son solo el origen de la mudanza: kimun los lee tal cual mientras existan, no se les agrega nada, y ese lector se borra al terminar (M3 y M7). Reemplaza la decisión del mismo día de dejar las instancias en sldb. | JP, 2026-12-17 ([decisiones](../../desk/drawer/plans/modelo-coherente/decisiones.md)) |

## 2. Dónde vive y cómo se verifica (construido el 2026-12-17)

`kimun-plugin-specir` (`proyectos/kimun-plugins/kimun-plugin-specir`, `main` `01947dd`):

- **`specir/onto` (anillo 1), escrita a mano.** Una clase por cosa del sistema (`ApiOperation`, `Handler`,
  `DomainEntity`…), no por documento (`ApiOperationDoc`); las 24 relaciones de specIR; correspondencias con los
  estándares compilados (`schema:EntryPoint`, `odrl:Policy`, `schema:SoftwareSourceCode`); y las reglas de
  `src/specir/data/rules.yaml` como formas SHACL (`error` es `sh:Violation`, `alert` es `sh:Warning`).
- **`specir/readers` (anillo 3).** Lee un store de sldb sin copiarlo. La identidad de un elemento es el nombre de su
  documento en sldb: `.sldb/store.yaml` tipa cada documento por su modelo (así un elemento sin relaciones queda
  tipado, que es lo que las formas necesitan para pillarlo), cada `RelationDoc` da su `(R A B)` y un `Link` con su
  procedencia, y cada nodo da sus propiedades.
- **El veredicto.** `kimun doctor` (categoría `shapes`) da el reporte completo. Para un hecho,
  `(operational-value id {:context "specir.onto"})` responde `true` (una forma lo cubre y se cumple), `false` (viola
  una) o `unknown` (ninguna forma lo cubre: mundo abierto). Probado con el store del blog: cumple, y una acción sin
  efecto o una relación con procedencia inventada salen como `sh:Violation`.

Lo que falta de kimun y de sldb para cerrar el circuito está pedido en sus inbox (2026-12-17):

- **A kimun:**
  - que un comando de plugin pueda pedir el veredicto SHACL; por eso no hay `specir check`;
  - `kimun check --context`;
  - `sh:or` sobre formas anónimas;
  - retirar o actualizar `stores ingest --from-v1`, que lee shards que sldb ya no escribe;
  - el paquete `2.0.0-alpha.1` no encuentra su adaptador SHACL.
- **A sldb:** resuelto en su `main` (`5847eb8c7`): `KimunWorkspaceBridge` ya entrega el veredicto completo.

## 3. Cómo encajan las ontologías

Cada estándar es una ontología que kimun compila desde su fuente oficial a relaciones `(R A B)`. Las ontologías no se
funden: se superponen y se conectan por correspondencias explícitas (`skos:exactMatch`, `skos:closeMatch`). Hay tres
niveles:

1. **Un núcleo, que no se inventa: se toma de W3C y se le roban a REA los contratos que W3C no tiene.**
   - Procedencia: PROV-O (`prov:wasDerivedFrom`, `prov:wasAttributedTo`). Nuestro `origen` es la clase de actividad
     que produjo el hecho; REA usa las mismas cuatro (`observed`, `derived`, `inferred`, y `unknown` cuando las
     fuentes chocan).
   - Anclas: Web Annotation (`oa:Annotation` con su selector), que es lo que ya hacen las anclas de sldb y de kimun.
   - Cumplimiento: una obligación del spec es una forma SHACL; el veredicto es el `sh:ValidationReport`. El
     `UNKNOWN` de kimun (ninguna forma lo cubre) es el "conservar lo que se desconoce" de los fundamentos (§8).
   - Políticas: ODRL (`odrl:Policy`, permiso, prohibición, obligación).
   - Lo que se roba de REA: la evidencia con identidad (`evidence_id`, `subject`, la evidencia de la que nace) en vez
     del campo de texto `evidencia`, y el registro de lo que no se sabe como entradas con estado en vez del campo
     `desconocidos`. Se modelan como `prov:Entity` con sus relaciones, no como clases nuevas.
2. **Un módulo por aspecto** (§4), con el subconjunto de su estándar. Hoy está el de software (`specir/onto`).
3. **Las correspondencias entre módulos y estándares**, que kimun verifica, y las relaciones cruzadas (§5).

## 4. Los aspectos

"Hoy" es lo que specIR declara; "falta" es lo que el aspecto necesita; "se ancla a" es lo que el código ya dice
y el spec no repite.

| Aspecto | Pregunta | Estándar (subconjunto) | Hoy en specIR | Falta | Se ancla a |
|---|---|---|---|---|---|
| Interfaz | ¿Qué puede hacer una persona y dónde? | IFML: view container, view component, event, navigation flow | pantallas, acciones, controles, campos; vistas, estados e instancias (`ui-model`) | — | el componente y su docstring o JSDoc |
| API | ¿Qué recibe y devuelve el sistema? | Hydra (borrador de un Community Group del W3C), con OpenAPI como fuente que se lee | operaciones, campos, handlers | — | el contrato OpenAPI y el handler |
| Dominio y operaciones | ¿Qué cosas existen y qué se puede hacer con ellas? | UML: clase, asociación, operación | entidades, atributos, operaciones, capacidades | herencia y conformidad de metamodelos (Fase 2 del plan) | la clase o función y su docstring |
| Estados | ¿En qué situación están las cosas y cómo cambian? | UML state machines; SCXML (W3C, compilado en kimun) para ejecutar | estados y la relación `transitions` | máquinas compartidas como tipo del dominio, no solo de la UI | la máquina en el código |
| Políticas y contexto | ¿Quién puede hacer qué y bajo qué condición? | ODRL (compilado en kimun); OCL para invariantes; SBVR para la regla en lenguaje de negocio | `Policy` (`skos:closeMatch odrl:Policy`) | la regla como restricción chequeable, no solo como frase | el chequeo de permiso en el backend |
| Negocio | ¿Para qué existe esto y qué reglas lo gobiernan? | BMM: objetivo, medio, directiva. SBVR: vocabulario y reglas | nada (los átomos de deskops, por migrar) | todo | — (no está en el código: es lo que está más arriba) |
| Procesos | ¿En qué orden pasan las cosas y quién las hace? | BPMN: proceso, tarea, evento, gateway, carril | solo la notación BPMN | proceso, tarea y su relación con las operaciones del dominio | el orquestador o el job |
| Datos y ETL | ¿De dónde viene cada dato y cómo se transforma? | CWM: relacional y transformación (fuente, destino, linaje); DCAT (compilado en kimun) para los conjuntos | `Table` con columnas copiadas del código | transformación, job y linaje; y quitar la copia de columnas | el modelo ORM, la migración y el job ETL |
| Arquitectura | ¿En qué piezas se parte y qué puede depender de qué? | UML de componentes y despliegue | `Piece`, `depends-on`, `deploys` | invariantes de arquitectura como formas | los paquetes y sus imports |
| Testeo | ¿Qué prueba que el sistema cumple? | UTP: contexto de prueba, caso, veredicto | `accepted-by` hacia un contrato de aceptación | el caso de prueba como clase que verifica una forma | la función de test y su docstring |
| Linting y reglas de código | ¿Qué forma tiene que respetar el código? | sin estándar OMG; la regla es una restricción como en OCL | nada | la regla y el lint que la hace cumplir, como materialización | la configuración del linter |
| Conocimiento estable | ¿Por qué es así, y qué no hay que hacer? | ADR; cada hecho con la clase que le toca, no un "átomo" genérico | se usan los modelos de deskops | las clases y la migración de los átomos existentes | no siempre se ancla: cada clase declara cómo se verifica |

## 5. Las relaciones que unen los aspectos

La cadena del blog (control → acción → operación de API → handler → operación de dominio → tabla) ya existe en
`specir/onto`, y `specir impact` la recorre sobre un store de sldb. Faltan las que conectan los aspectos nuevos:

- Negocio → dominio: una capacidad `realiza` un objetivo (BMM); una política `implementa` una regla de negocio (SBVR).
- Procesos → dominio: una tarea de proceso `ejecuta` una operación de dominio.
- Datos: un job ETL `lee` y `escribe` tablas; una columna `deriva_de` otra (linaje, CWM; `prov:wasDerivedFrom`).
- Arquitectura: una pieza `implementa` operaciones y entidades; una forma de arquitectura restringe sus dependencias.
- Cumplimiento: un caso de prueba o un lint `verifica` una forma; una forma exige algo de un elemento.
- Conocimiento: una decisión o una restricción `explica` o `restringe` un elemento (los roles con nombre que pide deskops).

## 6. Qué es spec y qué es derivado

Por la regla de §1, cada aspecto tiene dos capas, y sldb las distingue por la autoridad que pone a cada documento,
según la tabla de IR05 ([`procedencia-y-divergencia.md`](../decisiones/procedencia-y-divergencia.md)):

| `origen` | Autoridad en sldb | Qué es |
|---|---|---|
| `observado` | `generated` | lo que un extractor leyó tal cual del código |
| `derivado` | `theorem` | lo que una regla estática concluye de lo observado |
| `inferido` | `authored` (por un agente) | lo que propone un LLM |
| `declarado` | `authored` | lo que el código no dice solo: el objetivo, la regla de negocio, la política, la capacidad y para quién es, el porqué |

Lo observado y lo derivado se recalculan y nunca se editan. Hasta el 2026-12-17 el extractor escribía todo con la
autoridad del modelo: los nodos como `authored`, como si los hubiera escrito una persona, y las relaciones
derivadas como `generated`. Ahora `write_plan` sella una autoridad de máquina, nunca `authored`
(`tests/extract/test_authority_by_origin.py`). sldb sella una sola por transacción y deshacer es suyo, no de specIR,
así que un lote que mezcla observado y derivado queda `generated` entero; sldb confirmó el 2026-12-17 que el lote
lleva una sola. No se pide más: la autoridad por hecho se resuelve en kimun, donde va a vivir specIR.

Un elemento declarado se ancla al docstring del código que lo implementa. Cuando el docstring cambia, el código
cambió lo que dice de sí mismo, y el hecho vuelve a "sin verificar" hasta que alguien confirme que sigue
cumpliéndose.

## 7. Orden

Las macrotareas, sus dependencias y cuándo termina cada una están en
[`desk/drawer/plans/modelo-coherente`](../../desk/drawer/plans/modelo-coherente/README.md). Se construye en
`kimun-plugin-specir`; los stores de sldb se leen con sus lectores.

Decidido por JP el 2026-12-17, en `decisiones.md` de ese plan:

- Lo copiado del código se recalcula y no se versiona. Se guarda solo lo esencial; el detalle se lee por el ancla.
- Se modelan todos los aspectos de §4, no uno elegido.
- Hydra es el vocabulario para describir APIs en todos nuestros sistemas. Lo compila kimun y los demás lo toman de ahí.

## 8. Preguntas abiertas

1. Cómo se verifica cada clase que no se puede anclar (arquitectura, estilo, ADR).
