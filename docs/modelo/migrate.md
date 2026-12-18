# migrate.sh: de los átomos de deskops a kimun

`scripts/migrate.sh` (M3b) muda a un proyecto kimun los átomos de conocimiento de deskops. Se ensaya sobre una copia; correrlo sobre specIR real es M3c.

```
scripts/migrate.sh --deskops <checkout de deskops> --project <proyecto kimun>
                   [--lista desk/drawer/plans/modelo-coherente/m3-grupos.yaml] [--onto <paquete specir/onto>]
```

Usa `$KIMUN_BIN` (o `kimun` del PATH) y siempre `KIMUN_NO_RESIDENT=1`. Solo lee deskops: no escribe nada en su checkout.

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
- El origen, `deskops:desk/atoms/<ruta>@<sha>` (sha = `git rev-parse HEAD` del checkout; si hay cambios sin commitear en `desk/atoms`, el informe lo dice), en `dcterms/source`.
- `spec-status` en `por-implementar`: nada entra como implementado.

El id del término es el del átomo sin `atom-`. Si lo que queda empieza con un dígito (kimun lo lee como número), se conserva el prefijo.

## Cómo escribe

Un `kimun declare add` por átomo, con todas sus formas dentro de un `(do ...)`: kimun acepta una sola forma por llamada y cada llamada evalúa el proyecto entero (unos 5 s), así que una llamada por forma tardaría más de una hora. El `(do ...)` entra completo o no entra.

Como un archivo creado con `--context` trae un `(ns ...)` sin `:require`, el script lo crea con una forma semilla, completa el `ns` con `kimun edit` y retira la semilla con `declare remove`. Si el proyecto no tiene `kimun.lock.edn`, escribe uno con el paquete `specir/onto`.

Desviación de la tarea: kimun rechaza una cadena como objeto de `prov/wasDerivedFrom` (es relación de objeto), así que el origen va en `dcterms/source`, que sí admite texto.

## Qué no muda y por qué

- Grupos `otro` y `no sé`: la tabla no los muda.
- Los de `de_proceso`: quedan como pills en deskops.
- Un átomo que no se encuentra, no se lee o no trae título o `## Answer`: no detiene el script; va a la lista de no mudados con su motivo.

## Informe

`<proyecto>/kimun/specir/migrate-informe.md`: mudados por clase, no mudados con su motivo, los de proceso y los dudosos (fila con `duda` o `segundo_grupo`) con su segundo grupo, para revisión de una persona. Un dudoso se muda por su primer grupo.
