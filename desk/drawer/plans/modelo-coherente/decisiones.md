# specIR: decisiones antes de armar las tareas

Son ocho. Cada una cambia qué tareas se crean o en qué orden. Lo ya decidido no se vuelve a preguntar: la ontología
vive en kimun y las instancias en sldb, el conocimiento de proceso son pills y se queda en deskops, y el spec no
repite lo que dice el código.

Doy por hecho lo siguiente; si algo está mal, coméntalo sobre la línea:

- API usa OpenAPI, aunque no sea un estándar OMG.
- specIR conserva los exportes de texto (`visual/`): deskops los usa para dibujar su flujo en BPMN.
- Los modelos que lleguen de deskops conservan sus nombres de clase.

## El spec y el código

:::question
¿Qué hacemos con lo que specIR copia del código (columnas, rutas, campos de API)?

Tu regla dice que el spec no repite el código. Pero el análisis de impacto y el chequeo de que cada campo de la pantalla venga de la API recorren esas copias, así que borrarlas del todo los rompe.

- [ ] Se recalcula y no se versiona — sigue en el grafo para impacto y chequeos, pero sale del spec y de git
- [ ] Se queda como hoy — versionado, marcado como generado por máquina
- [ ] Se borra del todo — el spec solo guarda lo declarado; hay que rehacer impacto y ese chequeo para que lean el código

Recommended: Se recalcula y no se versiona
:::

:::question
¿Qué aspecto nuevo modelamos primero, después del núcleo?

Hoy solo está modelada la cadena de la interfaz hasta la tabla. Testeo es el más corto, porque ya existen los contratos de aceptación, y es el que permite decir si el sistema cumple su spec.

- [ ] Testeo — qué prueba verifica qué obligación
- [ ] Datos y ETL — de dónde viene cada dato y qué job lo transforma
- [ ] Arquitectura — qué pieza puede depender de cuál
- [ ] Negocio — objetivos y reglas que gobiernan el sistema

Recommended: Testeo
:::

## Lo que viene de deskops

:::question
¿Cómo se mueven a specIR los modelos de átomos, ADR, protoátomos, crossroads y materializaciones?

Los usan cinco repos, con 744 átomos y 1.380 materializaciones. Como todo termina en kimun, migrar esos documentos ahora sería hacerlo dos veces.

- [ ] Se mueven los modelos, no los documentos — specIR los declara en Python y en kimun; deskops deja un alias y los cinco repos no se tocan hasta kimun
- [ ] Se mueve todo ahora — modelos y los cinco repos, uno por uno
- [ ] Solo en kimun — deskops conserva los modelos de Python hasta la migración

Recommended: Se mueven los modelos, no los documentos
:::

:::question
Cuando un protoátomo se convierte en átomo, ¿se borra o deja un resto?

El protoátomo es lo que deskops entrega al cerrar una tarea, antes de que specIR lo acepte como átomo. deskops propuso dejar un resto que apunte al átomo. Yo propongo borrarlo: el átomo cita la tarea y el commit, y git guarda lo demás.

- [ ] Se borra
- [ ] Deja un resto que apunta al átomo

Recommended: Se borra
:::

:::question
¿Cómo declara un repo un tipo que extiende a otro, por ejemplo una tarea de UI?

Es la especialización que pide deskops, y hoy no existe del lado de specIR. Si el tipo sale del spec, hay una sola fuente; si se escribe aparte, el spec y el tipo se pueden separar sin que nadie lo note.

- [ ] Se declara en el spec y specIR genera el tipo
- [ ] Se escribe el tipo a mano en sldb y el spec solo lo describe

Recommended: Se declara en el spec y specIR genera el tipo
:::

:::question
¿Quién avisa que cambió el código o el docstring al que algo está anclado?

Hoy sldb avisa cuando cambia un documento, pero no cuando cambia el código. Lo necesitan specIR, para saber que una afirmación quedó sin verificar, y deskops, para su trabajo.

- [ ] sldb, una vez para todos — hay que pedírselo; specIR y deskops se suscriben
- [ ] Cada repo revisa por su cuenta — se puede empezar ya, pero se hace dos veces

Recommended: sldb, una vez para todos
:::

## Orden de casa

:::question
¿Creo un repo privado en GitHub para el plugin de kimun?

La ontología y los lectores están en `kimun-plugin-specir`, que no tiene remoto: hoy existen solo en este computador.

- [ ] Sí, privado en tu cuenta — `jpcosec/kimun-plugin-specir`
- [ ] No, déjalo local por ahora

Recommended: Sí, privado en tu cuenta
:::

:::question
¿Qué hago con el análisis de `docs/reconstruccion/`?

Son seis páginas sin commitear, escritas antes de leer los documentos fundacionales, y parten de una versión achicada de specIR. La única que sigue sirviendo es la respuesta a deskops sobre especialización, anclaje y pills.

- [ ] Guardar solo la respuesta a deskops — se actualiza con lo que decidas acá; el resto se borra
- [ ] Guardar todo como registro
- [ ] Borrar todo

Recommended: Guardar solo la respuesta a deskops
:::

---

# Respuestas de JP (Plannotator, 2026-12-17, textuales)

### Answers to your questions

8 of 8 questions answered.

#### Q1. ¿Qué hacemos con lo que specIR copia del código (columnas, rutas, campos de API)? (line 16)
Answer: Se recalcula y no se versiona (your recommendation)
Note: Se copia solo lo escencial. En general sldb o kimun deberian ser capaces de leer lo anchoreado en O(N)

#### Q2. ¿Qué aspecto nuevo modelamos primero, después del núcleo? (line 28)
Answer: Other: Que importa esto aweonao, tienes que hacerlos todos.

#### Q3. ¿Cómo se mueven a specIR los modelos de átomos, ADR, protoátomos, crossroads y materializaciones? (line 43)
Answer: Se mueven los modelos, no los documentos (your recommendation)
Note: specIR declara un migrate.sh y un migrate.md (uno determinista y otro agentico que está para corregir los issues que puede tener el primero en cada caso).

#### Q4. Cuando un protoátomo se convierte en átomo, ¿se borra o deja un resto? (line 55)
Answer: Other:
> Veamos si esto es la heuristica correcta. Creo que lo correcto aca es que specIR tiene algo declarado pero en estado "por implementar" y al terminarse la tarea, deskops avisa a specIR; specIR checkea que los documentos esten bien, que los testeos corran, anchorea y cambia el estado a implementado. (cachai que por ejemplo habria que declarar que una feature está en cierta cosa y que se va a migrar a otra, o documentar distintas versiones de una UI). 
> 
> Hay cosas mas a alto nivel (arquitecturas, estilo de UI, ADRs) que no siempre van a ser anchoreables, ahi  tenemos que ver como funcionaria cada cosa.
> 
> Lo que en deskops eran atomos, en nuestro caso son solamente nodos del grafo de conocimiento. (podemos guardar atomo como documento metolodogico para algunas cosas igual, como por ejemplo cuando estamos reduciendo documentos, pero creo que va a ser mas transparente usar una ontologia pura de specIR)

#### Q5. ¿Cómo declara un repo un tipo que extiende a otro, por ejemplo una tarea de UI? (line 66)
Answer: Other: Se declara el modelo de documento en SLDB o kimun. Aca lo interesante es que por ejemplo si estoy documentando una UI, puedo tener declarar solamente una vez la api, solamente una vez el estilo y solamente una vez los componentes a usar y el documento que cubre todo, es en realidad una composicion transversal de todo. Las tareas para nuestro caso no aplican, los documentos que aplican son documentos estables; ADRs, spec, etc.

#### Q6. ¿Quién avisa que cambió el código o el docstring al que algo está anclado? (line 77)
Answer: Other: Kimun deberia poder hacer esto solo a traves de su merkle tree, sldb tambien.

#### Q7. ¿Creo un repo privado en GitHub para el plugin de kimun? (line 90)
Answer: Other: Aca lo primero es que decidai que wea vamos a usar. Y si, dale

#### Q8. ¿Qué hago con el análisis de `docs/reconstruccion/`? (line 101)
Answer: Guardar solo la respuesta a deskops (your recommendation)

I've reviewed this file and have 1 piece of feedback:

### 1. (line 9) Feedback on: "OMG"
> Hay algo que pueda hacer mejor la pega y sea igual de simple?


---

## Cómo se verifica cada clase (M1b, Plannotator, 2026-12-17)

Respuestas de JP a la propuesta de M1b, tal como llegaron. Las líneas 5, 26 y 42 son los títulos "Las cuatro formas",
"API y backend" y "Arquitectura y lo que no tiene código propio".

> # File Feedback
>
> ## Answers to your questions
>
> 3 of 3 questions answered.
>
> ### Q1. ¿La tabla queda así? (line 56)
> Answer: Sí, tal cual (your recommendation)
>
> ### Q2. ¿Cómo se verifica una política que no está en el código? (line 67)
> Answer: Todas con ancla
>
> ### Q3. ¿Qué pasa con la aceptación de una persona cuando el elemento cambia? (line 79)
> Answer: Vence (your recommendation)
>
> I've reviewed this file and have 3 pieces of feedback:
>
> ## 1. (line 5) Feedback on: "or"
> > lo que te falta en la formula es el motor shacl/owl de kimun.
>
> ## 2. (line 26) Feedback on: "API"
> > Aprovecha de ver como adecuar esto al estandar de hydra, creo que puede ayudar a ordenar caleta la wea
>
>
> ## 3. (line 42) Feedback on: "Arquitectura"
> > Preocupate que esto sea extensible.
>
> Decidamos si todo esto va a vivir en SLDB o en KIMUN, creo que estar mezclando tanta wea es detrimental a la calidad final del producto.
>
> ---

## sldb o kimun (2026-12-17)

Pregunta: ¿dejamos todo specIR en kimun, con sldb solo como origen de la mudanza? JP: "dale, me parece bien".

- En kimun: clases, reglas, anclas, estados y los documentos nuevos del spec.
- En sldb: lo que ya existe, sin agregarle nada. El lector lo trae a kimun y se borra al terminar la mudanza.
- El desk de specIR sigue en deskops, que por ahora usa sldb. deskops y graph_ui tampoco se mueven con esto.

## 2026-12-18: la tabla de M3 se responde con el W3C

JP, ante las preguntas de la tabla de clases de M3: "al respecto de las preguntas que me estay haciendo. Esa es la respuesta", es decir, lo que dicen las ontologías del W3C. Aplicado:

| Grupo | Clase | Por qué |
|---|---|---|
| definición | `Term`, subclase de `skos:Concept`, con `skos:definition` y `skos:inScheme` | SKOS lo cubre entero |
| restricción, estándar | `Constraint`; si es comprobable, la regla es una `sh:NodeShape` (`checked-by-rule`); la norma externa con `dcterms:conformsTo` | SHACL y DCMI |
| política | `Guideline`, subclase de `odrl:Policy`; lo que exige va como `odrl:duty` y lo que prohíbe como `odrl:prohibition` | ODRL es el estándar de políticas; la `Policy` de ejecución sigue aparte |
| decisión | `Decision`, propia, con PROV-O para quién decidió (`prov:wasAttributedTo`) y `dcterms:isReplacedBy` | el W3C no tiene ADR |
| capacidad | `Capability`, propia | el W3C no tiene capacidad |
| origen de lo mudado | `prov:wasDerivedFrom` hacia un nodo `prov:Entity` del átomo de deskops | PROV-O; no un texto en `dcterms:source` |

La pregunta de M2 se responde con la misma regla.

## 2026-12-18: M2 con la misma regla

- La tabla de lo esencial (m2-lo-esencial.md) queda tal cual.
- Los títulos se guardan como `rdfs:label` y se recalculan en cada pasada. RDFS y SKOS esperan un nombre legible por recurso, para no abrir el código al dibujar.
- Lo extraído lleva su origen en PROV-O: `prov:wasGeneratedBy` hacia la pasada de extracción, una `prov:Activity` con su commit. El `derivado` de hoy se expresa así.

## 2026-12-18: el contrato del aviso de cierre (M6), acordado con deskops

Acordado por mensaje directo con la sesión de deskops (especificar-deskops-ingenieria-inversa), que lo implementa de su lado.

- Una tarea dice qué elemento del spec implementa con una referencia `spec:<id>`, donde `<id>` es el nodo en kimun de specIR
  (contexto `specir.spec`). `closeout verify` de deskops comprueba que el id es válido (no vacío, sin espacios). No lo valida contra kimun.
- Al cerrar una tarea con al menos un `spec:`, deskops manda a specIR una nota de inbox de kind `suggestion`, con el título
  `cerrada: <task-id>` y un cuerpo YAML con exactamente cinco claves: `task`, `commit` (sha o `repo-<name>:<sha>`), `tests`,
  `materializations` e `implements` (ids sin el prefijo). Si el envío falla, el cierre no se deshace: queda como alerta en el
  closeout y en doctor.
- specIR, al recibirla:
  1. Comprueba que el commit existe y que cada test está en él.
  2. Por cada elemento declara en kimun (PROV): `verified-at` con el sha, y `evidenced-by` hacia una evidencia `prov/Entity` con
     `dcterms/identifier` "<repo>:<ruta>@<sha>", generada (`prov/wasGeneratedBy`) por el cierre, que es un `prov/Activity` con el
     id de la tarea.
  3. Hace `message ack` con el resultado, o con el motivo de lo que no pudo.
- Sin `spec:` no hay aviso.
- Ajuste acordado el mismo día: si la tarea la cierra un repo que no es specIR, `commit` va como `repo-<name>:<sha>` y sus
  tests como `repo-<name>:<ruta>`. `<name>` es el id de la entrada de `specir/desk/registry/repo-*.md` cuyo checkout es el del
  repo que cierra; si no hay ninguna, usa su project_identity. Si specIR cierra su propia tarea, el sha y las rutas van sueltos.
  deskops lo integró en 82cf2371a y sigue con este ajuste.

## 2026-12-18: taxonomía de ontologías

JP corrigió el uso del W3C para todo: "w3c es para algunas cosas, un ADL como acme es para otra; el secreto es saber decidir qué ontología representa qué cosa".

Tres capas, todas en el anillo 1 de kimun (la capa dice qué representa una ontología, el anillo de qué puede depender):
- **representación:** RDF, RDFS, OWL, SHACL.
- **transversal:** SKOS, PROV-O, Dublin Core, ODRL.
- **aspecto:** el estándar del dominio decide qué conceptos existen. Arquitectura: ADL (Acme) y C4. Procesos: BPMN. Dominio: UML de clases. Interfaz: IFML. Contratos: OpenAPI y Hydra para HTTP, AsyncAPI para eventos. Datos: DCAT. Pruebas: EARL. Linting: SARIF. Estilo: Design Tokens CG.

Cada ontología es un brick de kimun (Polylith): `(R A B)` es el medio común, la interfaz son sus términos públicos, y la base es el lenguaje del anillo 3 que lee la sintaxis propia del estándar. El plan completo, con lo que le falta a kimun (interfaz declarada, chequeo de interfaz, capa en el manifiesto, `pkg doc` autodocumentado, paquetes de aspecto), está en `kimun/desk/drawer/plans/taxonomia-de-ontologias/README.md`.

Abierto, decide JP después: si las ontologías de aspecto son todas patrimonio de kimun o cada una pasa por un caso particular.
