# migrate.sh: de los átomos de deskops a kimun

`scripts/migrate.sh` (M3b, M3e, M3f) muda a un proyecto kimun los átomos de conocimiento de un checkout de origen: deskops (lista `m3-grupos.yaml`) o specIR (lista `m3-grupos-specir.yaml`). Se ensaya sobre una copia; correrlo sobre specIR real es M3c.

```
scripts/migrate.sh --checkout <checkout de origen> --project <proyecto kimun>
                   [--origen <nombre, por defecto deskops>] [--lista desk/drawer/plans/modelo-coherente/m3-grupos.yaml] [--onto <paquete specir/onto>]
```

Usa `$KIMUN_BIN` (o `kimun` del PATH) y siempre `KIMUN_NO_RESIDENT=1`. `--deskops` es sinónimo de `--checkout`. `--origen` solo nombra el origen: da el prefijo del nodo de origen (`<nombre>.atoms/<id>`) y el identificador (`<nombre>:desk/atoms/<ruta>@<sha>`); specIR usa `--origen specir`. Solo lee el checkout de origen: no escribe nada en él.

## Qué hace

La lista (`m3-grupos.yaml`) da el grupo de cada átomo. La tabla de grupos está al principio del script y es supuesta hasta que JP la confirme:

| grupo | clase |
|---|---|
| decisión | `specir.onto/Decision` |
| política | `specir.onto/Guideline` |
| definición | `specir.onto/Term` |
| restricción, estándar | `specir.onto/Constraint` |
| capacidad | `specir.onto/Capability` |

De cada átomo se lee `desk/atoms/**/<id>.md` (frontmatter y sección `## Answer`; en un ADR, `## Context`, `## Decision` y `## Consequences`) y se declara en `kimun/specir/conocimiento.clj` (contexto `specir.conocimiento`):

- `rdf/type` con su clase y `dcterms/title`.
- El texto: `skos/definition` en un Term; `dcterms/description` en los demás. Un ADR se muda siempre como Decision, y su contexto y consecuencias van en `decision-context` y `decision-consequences`.
- El origen en PROV-O: `(prov/wasDerivedFrom <id> <origen>.atoms/<id>)`, con `<origen>.atoms/<id>` declarado `prov/Entity` y su `dcterms/identifier` `<origen>:desk/atoms/<ruta>@<sha>` (sha = `git rev-parse HEAD` del checkout; si hay cambios sin commitear en `desk/atoms`, el informe lo dice).
- Cada `Term` va en el esquema SKOS de specIR: `(skos/inScheme <id> specir.onto/Vocabulario)`.
- `spec-status` en `por-implementar`: nada entra como implementado.

El id del término es el del átomo sin `atom-`. Si lo que queda empieza con un dígito (kimun lo lee como número), se conserva el prefijo.

## Cómo escribe

Un `kimun declare add` por átomo, con todas sus formas dentro de un `(do ...)`: kimun acepta una sola forma por llamada y cada llamada evalúa el proyecto entero (unos 5 s), así que una llamada por forma tardaría más de una hora. El `(do ...)` entra completo o no entra.

Como un archivo creado con `--context` trae un `(ns ...)` sin `:require`, el script lo crea con una forma semilla, completa el `ns` con `kimun edit` y retira la semilla con `declare remove`. Si el proyecto no tiene `kimun.lock.edn`, escribe uno con el paquete `specir/onto`.

`prov/wasDerivedFrom` es una relación de objeto: apunta a un nodo, no a un texto. Por eso el átomo de origen es un nodo `prov/Entity` y el texto de su ruta va en su `dcterms/identifier` (decisión de JP del 2026-12-18: el modelo usa los términos del W3C).

## Qué no muda y por qué

- Grupos `otro` y `no sé`: la tabla no los muda.
- Los de `de_proceso`: quedan como pills en su repo de origen.
- Un id que ya existe en el proyecto (el mismo término mudado desde dos repos) no se pisa: se conserva el que entró primero y el otro va a no mudados con el motivo "ya existe un término con ese id". El choque se mide por el id del término sin prefijo.
- Un átomo que no se encuentra, no se lee o no trae título o `## Answer`: no detiene el script; va a la lista de no mudados con su motivo.

## Informe

Un átomo del checkout que la lista no nombra (ni en atomos, ni en de_proceso, ni en retirados) no se muda y queda en la sección "Sin fila en la lista": ninguno se pierde en silencio.

`<proyecto>/kimun/specir/migrate-informe.md` (para otro origen, `migrate-informe-<origen>.md`): mudados por clase, no mudados con su motivo, los de proceso y los dudosos (fila con `duda` o `segundo_grupo`) con su segundo grupo, para revisión de una persona. Un dudoso se muda por su primer grupo.

## `--spec`: los nodos y relaciones del spec (M3f)

```
scripts/migrate.sh --spec --project <copia de un proyecto kimun con el store de sldb>
```

El proyecto es una copia con el store de sldb, bajo git, y un `kimun.lock.edn` con `specir/onto` y `specir/readers`. No muda átomos ni toca el checkout de origen. La fuente no se reimplementa: `kimun declare read --format json` trae en `data.read-propositions` lo que los readers sacan del store (`r`, `a`, `b`; `b` es `{"term": ...}` o un literal), y esa es la entrada.

1. Guarda los hallazgos de `kimun doctor` de la categoría `shapes` como conjunto de `(code, doc, detalle)` ("antes", leyendo el store).
2. Declara cada proposición como la forma `(r a b)` en `kimun/specir/spec.clj`, contexto `specir.spec`. `a` y `b` son símbolo si son `{"term": X}` (X ya viene calificado) y cadena EDN si son literales. Se usa el mismo truco de `ns` de arriba, con un `require` donde cada prefijo que aparece en las proposiciones es su propio alias (`[vocab.rdf :as vocab.rdf]`). Las formas de un mismo sujeto (`a`) van juntas en un `(do ...)`; si kimun lo rechaza, no queda nada declarado y se reintenta forma por forma. Una proposición repetida se declara una vez.
3. Una forma que kimun rechaza no detiene el script: queda pendiente con el mensaje de error del JSON de kimun (`ok` en `false`).
4. Copia el proyecto ya declarado a `<proyecto>-sin-readers`, le reescribe el lock solo con `specir/onto` (sin readers: no se lee el store) y vuelve a correr `doctor` ("después").

El informe `<proyecto>/kimun/specir/migrate-informe-spec.md` da proposiciones leídas, únicas, declaradas y pendientes (cada una con su error y agrupadas por error), y la comparación de los hallazgos de shapes: `IGUALES`, o la diferencia exacta (solo antes / solo después). El script sale con 0 si son iguales y con 1 si difieren; en ese caso la tarea no cierra como hecha y la diferencia se reporta. No borra el store ni los readers (eso es M7).
