---
sldb:
  by: agent
  at: '2026-12-17T01:19:32Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: specir
# ISO 8601 timestamp
created_at: '2026-12-16T22:19:23'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Spec de las responsabilidades que pasan de deskops a specIR

_Describe the incoming message with enough evidence to triage._

Spec acordado con JP el 2026-12-16. Fuente versionada: deskops docs/reconstruccion/a-specir.md (commit 92e09f9bc). Lo copio entero:

Decisión de JP: specIR es dueño del **conocimiento estable** (átomos y specs); deskops queda como la capa de
**orquestación y workflow** y es dueño del **conocimiento transitorio** (lo que se sabe mientras se trabaja).
sldb es el mecanismo de los dos. Plan: `desk/drawer/plans/conocimiento-a-specir/README.md`.

## 1. Lo que specIR pasa a poseer

| Responsabilidad | Qué es | Hoy en deskops |
|---|---|---|
| Átomo | una pregunta 5W1H, una respuesta; sin metadata de uso | `AtomDoc`, operaciones `add atom`, `atoms create/merge/delete/validate/citations` |
| ADR | decisión que va al spec: contexto, decisión, consecuencias, supersesión total o parcial | `AtomAdrDoc`, `desk/supersessions/`, reglas `rule-adr-*` |
| Protoátomo | conocimiento capturado antes de tipar; deja un stub al tiparse | `ProtoAtomDoc` |
| Crossroad y árbol de dominios | cada nodo padre de un tag `domain:` tiene su documento | `CrossroadDoc`, `atoms crossroad/tree/reorganize` |
| Namespaces de tags del conocimiento | declaración y chequeo de los tags de átomos | `atoms add-namespace`, la parte de átomos de `tag_namespaces` |
| Specs | contratos que formalizan átomos: entidades, estados, transiciones, políticas, entradas, salidas, prohibido | los YAML borrados; specIR ya modela `DomainEntityDoc`, `StateDoc`, `PolicyDoc`, `CapabilityDoc`… |
| Materialización | átomo → artefacto (doc, diagrama, test, código) con su validación | `MaterializationContractDoc` (1.380 en los cinco desks; 82% apunta a archivos que no existen) |
| Referencias entre átomos con rol | `source`, `constrains`, `validates`, `explains`, `contradicts`, `supersedes`, `raises_question` | hoy solo roles de cumplimiento (`references`, `documents`, `specifies`, `constrains`, `validates`) |
| Deriva del conocimiento | detectar que un documento ya no dice lo que dice su átomo, o un átomo lo que hace el código | `deskops drift check` (reporta y no dispara nada) |
| Diagramas y notaciones | ya son de specIR | — |

Los modelos se migran con los mismos campos; los imports viejos de deskops quedan como alias temporales hasta
que los cinco stores consumidores migren, y luego se borran.

**No se migran como átomos** los que describen código: 98 de los 260 átomos de deskops son notas de
implementación o de bugfix escritas para pasar la compuerta de cierre. Su historia queda en git.

## 2. Lo que deskops conserva

- **Conocimiento transitorio:** pills (contexto acotado para ejecutar una tarea o fase), comentarios,
  decisiones livianas que no van al spec, preguntas a una persona. Son documentos de ejecución: terminan
  borrados.
- **El workflow:** tipos de documento, estados, transiciones, reglas, hooks, roles, perfiles de runtime, vistas,
  registro de repos.
- **El anclaje como detector de mutaciones** del trabajo: un recibo, un pill, un test o un comentario anclado se
  entera de que lo anclado cambió. El mecanismo de anclaje es de sldb.

## 3. Contratos entre los dos

### 3.1 El conocimiento transitorio fluye al estable
Cuando se cierra la tarea que usó un pill (o una decisión liviana), lo que tenía de estable fluye a specIR
como átomo, o al código como test, lint o regla, y el documento de deskops se borra. Hay que acordar:
- quién decide a dónde va cada parte (`how`/`how_not` → regla o test; `why` → átomo): un juicio de modelo,
  una persona o una regla;
- qué recibe specIR: el pill entero o un pedido de átomo ya redactado;
- el rastro: el átomo nuevo cita la tarea y el commit de cierre; el pill borrado queda en git;
- si un test o lint generado cuenta como materialización del átomo, anclada al código.

### 3.2 Especialización
Un tipo de documento puede extender otro (una tarea de UI extiende la tarea con campos y hooks propios) y un
repo puede declarar su flujo extendiendo otro, sin Python. Los flujos se declaran con los modelos de specIR
(`StateDoc`, `PolicyDoc`, `DomainEntityDoc`) en el store del repo; specIR define cómo se extiende un spec
(herencia, qué se puede sobrescribir, qué no). sldb ya ofrece `create_model` y `__inherits__`.

### 3.3 Anclaje a código
Un átomo o una materialización anclada a una función debe enterarse de que la función cambió. El cambio de
estado de un ancla (`intact` → `changed` o `lost`) es un evento: specIR lo usa para su deriva (abre una nota en
el inbox de deskops, que la vuelve tarea `task.docs`); deskops lo usa para el trabajo (vencer un recibo, correr
un test).

### 3.4 Deriva → trabajo
specIR detecta la deriva y manda una nota al inbox del repo; deskops la tría y la vuelve tarea. specIR no edita
trabajo; deskops no edita conocimiento estable.

### 3.5 El spec de deskops vive en specIR
deskops escribe su propio spec (ciclo de vida, compuertas, políticas por tipo) con los modelos de specIR, y su
código lo lee. Material: [spec-recuperado.md](spec-recuperado.md), [principios.md](principios.md).
