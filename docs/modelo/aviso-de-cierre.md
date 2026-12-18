# El aviso de cierre de deskops (M6a)

Cuando deskops cierra una tarea que implementa un elemento del spec (una referencia `spec:<id>`), manda a specIR una nota de inbox de kind `suggestion` titulada `cerrada: <task-id>`. specIR la comprueba y declara en kimun la verificación del elemento. El contrato está en `desk/drawer/plans/modelo-coherente/decisiones.md`, sección "2026-12-18: el contrato del aviso de cierre (M6), acordado con deskops".

## La nota

El cuerpo es YAML con exactamente cinco claves:

```yaml
task: task-mc-m6a-...
commit: 1a2b3c4          # sha del repo que recibe la nota, o repo-<name>:<sha>
tests: [tests/test_x.py] # rutas, o repo-<name>:<ruta>
materializations: []
implements: [capability-x]   # ids del nodo en kimun, sin el prefijo spec:
```

`task` y `commit` son strings; las otras tres, listas de strings. Si falta o sobra una clave, o `implements` está vacío, la nota está mal formada.

## El comando

```
specir closeout-notice <nota> --project <proyecto kimun> [--repo nombre=ruta ...]
```

Se corre desde el checkout de specIR: un sha o un test sin prefijo se busca ahí. `repo-<name>` se resuelve con `desk/registry/repo-<name>.md` (`id` y `path`, relativo a la raíz); `--repo` tiene prioridad. El binario de kimun es `$KIMUN_BIN`, después `<SPECIR_WORKSPACE>/../kimun/bin/kimun`, después `kimun` del PATH.

Comprueba con git: `git cat-file -e <sha>^{commit}` para el commit y `git cat-file -e <sha>:<ruta>` para cada test (un test de otro repo que el del commit se rechaza: no hay sha contra el que comprobarlo). Cada elemento de `implements` tiene que ser sujeto de alguna proposición del contexto `specir.spec` (`kimun declare read`).

Si todo está bien, declara con `kimun declare add --to kimun/specir/spec.clj`:

- `(specir.onto/verified-at <el> "<sha>")`, como forma propia. Un `verified-at` anterior del elemento se quita antes con `kimun declare remove`; si kimun no puede (porque esa forma no está sola en su línea), conviven y la salida lo avisa.
- Por cada test, `(vocab.rdf/type evidence-<h> vocab.prov/Entity)`, `(vocab.dcterms/identifier evidence-<h> "<repo>:<ruta>@<sha>")`, `(specir.onto/evidenced-by <el> evidence-<h>)` y `(vocab.prov/wasGeneratedBy evidence-<h> closeout-<task>)`, con `h` los 12 primeros hex de sha1 de `<ruta>@<sha>`.
- `(vocab.rdf/type closeout-<task> vocab.prov/Activity)` y `(vocab.dcterms/identifier closeout-<task> "<task>")`.

Lo que ya está declarado no se repite. Si el `(ns specir.spec ...)` no pide un alias que las formas usan, se completa con `kimun edit`. Nunca se edita el `.clj` a mano.

## La salida y el ack

Una línea por elemento declarado (`declarado: <el> verified-at <sha>`) y una por rechazo (`rechazado: <elemento o test>: <motivo>`). Sale con 0 si no hubo rechazos, 1 si hubo, 2 si la nota está mal formada. Ese texto es la razón del ack, que hace quien corre el comando con el CLI de deskops:

```
deskops message ack <nota> --reason "<la salida del comando>"
```
