# El modelo coherente de specIR: macrotareas (2026-12-17)

Parte de [docs/modelo](../../../../docs/modelo/README.md) y de [la frontera con deskops](../../../../docs/modelo/deskops.md).
Las respuestas de JP están en [decisiones.md](decisiones.md). El DAG está en [dag.yaml](dag.yaml).

**Dónde vive: todo en kimun** (JP, 2026-12-17). Las clases, reglas, anclas, estados y documentos nuevos del spec van en
kimun, con `kimun-plugin-specir`. Los stores de sldb son solo el origen de la mudanza: se leen mientras existan, no se
les agrega nada y el lector se borra al final. En el specIR de Python no se agregan modelos nuevos.

Pruebas por nivel: una microtarea valida solo con el test que toca; la suite completa corre una vez, al cerrar la macro.

| Id | Macrotarea | Termina cuando | Depende de |
|---|---|---|---|
| M0 | Cerrar lo abierto | T1 a T7 de interfaz cerradas e inbox triado | — |
| M1 | Estado del spec y anclas | un elemento pasa de "por implementar" a "implementado" solo si sus pruebas corren, y cambiar su docstring le quita el "verificado" | M0 |
| M2 | Extracción liviana | lo extraído guarda identidad y ancla, el detalle se lee del código, nada de eso se versiona, e impacto da lo mismo que antes | M1 |
| M3 | Conocimiento como nodos, con su migración | `migrate.sh` muda a kimun una copia de los átomos de specIR y del spec de deskops, y `migrate.md` resuelve lo que quedó pendiente, sin perder nada en silencio y con el mismo veredicto | M1 |
| M4 | Todos los aspectos | cada aspecto tiene clases, relaciones, una forma y un caso del blog que cumple y otro que viola | M1, M2, M3 |
| M5 | Documentos por composición | el spec de una pantalla compone API, estilo y componentes declarados una sola vez, y cambiar uno se ve en todos | M4 |
| M6 | Aviso de deskops a specIR | cerrar una tarea dispara la comprobación y el cambio de estado, o un motivo de por qué no | M1 |
| M7 | specIR deja de usar sldb | specIR pasa su suite sin sldb instalado, y cada capacidad quedó portada con su test o retirada con su motivo | M3, M5 |

## Microtareas

Las de M0 y M1 están redactadas en el desk (fases `mc-f0` a `mc-f5` del Board), con sus pills y su revisión en frío. Las
de abajo, para M2 a M7, son el desglose previsto: se redactan al cerrar la fase de la que dependen.

- **M0.** Arreglar el import de `test_interface_models.py`: solo carga si otro test corrió antes, así que la validación
  de T1 falla sola. Cerrar T1 a T6, que ya están en `main`. T7. Triar el inbox.
- **M1.** Máquina de estados en SCXML. Ancla al docstring. Cómo se verifica cada clase que no se ancla. Versiones y
  migraciones (`prov:wasRevisionOf`, `dcterms:isReplacedBy`). Evidencia y desconocidos, probando antes REA sobre el blog.
- **M2.** Definir lo esencial por clase. Leer el detalle por el ancla en una sola pasada por archivo. Sacar lo extraído de git.
- **M3.** A qué clase va cada tipo de átomo. `migrate.sh`. `migrate.md`. Ensayo sobre una copia del desk de specIR.
- **M4.** Uno por aspecto, en serie, porque editan la misma ontología: API, dominio y herencia, testeo, arquitectura,
  datos y ETL, políticas y negocio, procesos (con el BPMN que pidió deskops), estilo y componentes, linting.
- **M5.** Relación de composición. Vista que arma el documento. La pantalla del blog como caso.
- **M6.** Acordar con deskops el aviso. Comprobación y cambio de estado. Prueba de punta a punta.
- **M7.** Tabla de cada módulo de `src/specir`: qué hace, quién lo usa y si kimun ya lo cubre. Portar o retirar cada uno.
  Borrar el lector de stores de sldb.

## Orden

M0, M1 (`mc-f1` en paralelo, `mc-f2` a `mc-f5` en serie) y después M2, M3 y M6. M4 cuando cierren M2 y M3, luego M5, y al final M7. M1, M3 y M4 editan la ontología, así que van en serie.

Queda para después la síntesis: proponer cambios y pruebas desde el modelo (Fases 3 y 6 del plan original).

## API: qué usar en vez de solo OpenAPI

Decidido por JP el 2026-12-17: **Hydra** para la ontología y **OpenAPI** como fuente que se lee.
- Hydra ya es un vocabulario RDF de APIs (operación, método, qué recibe, qué devuelve), o sea `(R A B)` sin traducir.
  Lo compila kimun. Hoy su compilador pierde las relaciones centrales (`expects`, `returns`, `supportedOperation`)
  porque Hydra las tipa como `hydra:Link`; está avisado en su inbox, y M4 lo necesita resuelto para el aspecto API.
- Es un borrador de un Community Group del W3C, no una recomendación.
- OpenAPI no se reescribe: los frameworks lo generan del código, y specIR se ancla ahí.

## Estado de M4 (2026-12-18)

Integrados en kimun-plugin-specir, cada uno con un test que declara un caso que cumple y otro que viola cada forma:

| Aspecto | Micro | Commit | Vocabulario del W3C |
|---|---|---|---|
| dominio y herencia | M4b | 0c2bf60 | OWL 2 (rdfs:subClassOf con punning) |
| arquitectura | M4d | 19cd1a8 | owl:deprecated, dcterms:isReplacedBy |
| datos y ETL | M4e | 13b934a | PROV (prov:used, prov:generated), DCAT |
| políticas y negocio | M4f | 91bedc7 | ODRL |
| estilo y componentes | M4h | 302803b | SKOS; formato del Design Tokens CG |
| linting | M4i | 17e475a | dcterms:identifier |
| procesos (en specIR) | M4g | bba34a38, b4f13261 | BPMN; los tres pedidos de deskops |

Esperan a kimun, con nota en su inbox (sin subir al origin de kimun hasta que JP lo autorice):
- API: que el compilador de Hydra no pierda `expects`, `returns` ni `supportedOperation`.
- testeo: que kimun compile EARL (`earl:TestCase`, `earl:Assertion`, `earl:outcome`).

Falta para cerrar la macro: su criterio pide un caso **del blog** que cumple y otro que viola por aspecto. Las micros lo prueban
con casos declarados en el test, no con el blog. Antes de cerrar M4 hay que declarar sobre el blog (tests/fixtures/blog_app)
los hechos de cada aspecto y comprobar el veredicto de shapes, en la fase final de la macro.
