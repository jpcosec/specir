# migrate.sh: de los átomos de deskops a kimun

`scripts/migrate.sh` (M3b, M3e) muda a un proyecto kimun los átomos de conocimiento de un checkout de origen: deskops (lista `m3-grupos.yaml`) o specIR (lista `m3-grupos-specir.yaml`). Se ensaya sobre una copia; correrlo sobre specIR real es M3c.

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

`<proyecto>/kimun/specir/migrate-informe.md` (para otro origen, `migrate-informe-<origen>.md`): mudados por clase, no mudados con su motivo, los de proceso y los dudosos (fila con `duda` o `segundo_grupo`) con su segundo grupo, para revisión de una persona. Un dudoso se muda por su primer grupo.
