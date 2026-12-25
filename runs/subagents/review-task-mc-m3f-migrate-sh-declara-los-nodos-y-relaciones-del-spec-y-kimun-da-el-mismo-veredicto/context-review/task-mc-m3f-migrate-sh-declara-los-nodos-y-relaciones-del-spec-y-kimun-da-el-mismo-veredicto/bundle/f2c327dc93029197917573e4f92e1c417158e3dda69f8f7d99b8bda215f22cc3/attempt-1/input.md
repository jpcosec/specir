FILE:desk/tasks/task-mc-m3f-migrate-sh-declara-los-nodos-y-relaciones-del-spec-y-kimun-da-el-mismo-veredicto.md
---
sldb:
  by: agent
  at: '2026-12-18T07:07:55Z'
  authority: generated
  via: save_document_payload
id: task-mc-m3f-migrate-sh-declara-los-nodos-y-relaciones-del-spec-y-kimun-da-el-mismo-veredicto
status: draft
summary: ''
tags:
- topic:modelo-coherente
current_node: ritual-execution
history: []
references:
- task-mc-m3-conocimiento-como-nodos-con-su-migracion
- task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh
- repo-kimun-plugin-specir:4508643
depends_on:
- task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh
pills: []
files:
- scripts/migrate.sh
- docs/modelo/migrate.md
- tests/test_migrate.py
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# mc M3f migrate.sh declara los nodos y relaciones del spec y kimun da el mismo veredicto

## Rationale

_Explain why this task exists or the business driver behind it._

M3 cierra cuando, sobre copias, todo átomo, nodo y relación queda convertido o listado como pendiente, ninguno se pierde en silencio, y kimun da sobre lo mudado el mismo veredicto que daba leyendo el store de sldb (Done When de task-mc-m3-conocimiento-como-nodos-con-su-migracion). Los átomos los cubren M3b, M3d y M3e. Los nodos y relaciones del spec hoy solo se leen del store con los readers de kimun-plugin-specir (specir/readers, readers.clj); todavía no hay formas declaradas que puedan reemplazar al store.

## Goal

_Describe the concrete result this task must produce._

migrate.sh --spec toma las proposiciones que los readers sacan del store de sldb y las declara como formas en kimun/specir/spec.clj, en un proyecto kimun que es una copia. Sobre esa copia, kimun doctor da los mismos hallazgos de shapes antes de declarar (leyendo el store) y después (con las formas declaradas y sin los readers).

## Scope

_State what is in scope and what is out of scope._

specIR: scripts/migrate.sh, docs/modelo/migrate.md y tests/test_migrate.py. Fuera: borrar el store o los readers (es M7), tocar el plugin y mudar los repos de verdad.

## Implementation Path

_Outline the expected implementation route or affected surface._

Empieza cuando cierre M3e (task-mc-m3e-los-42-atomos-de-specir-tienen-grupo-y-se-mudan-con-migrate-sh), porque las dos tocan migrate.sh.
1. Robar la fuente, no reimplementarla: las proposiciones del spec ya las produce el reader. kimun declare read --format json da data.read-propositions; cada una tiene r, a y b (b es {"term": ...} o un literal). Esa es la entrada. migrate.sh no vuelve a parsear el store.
2. migrate.sh --spec --project <copia>: corre declare read en la copia (que tiene el store de sldb y kimun.lock.edn con specir/onto y specir/readers), toma las read-propositions y las declara con kimun declare add --to kimun/specir/spec.clj --context specir.spec. Usa el mismo truco de ns que ya tiene el script para los átomos, y las formas de un mismo sujeto juntas en un (do ...).
3. Una proposición que kimun rechaza al declararla no detiene el script: va a "no mudados" con el error. El informe da cuántas se leyeron, cuántas se declararon y cuáles quedaron pendientes.
4. Veredicto: antes de declarar, guardar los hallazgos de kimun doctor (categoría shapes: code, doc y detalle). Después, en una segunda copia que tiene el spec.clj declarado y el lock solo con specir/onto (sin readers, para que no se lea el store), volver a correr doctor. El informe compara las dos listas: iguales, o la diferencia exacta.
5. tests/test_migrate.py: un caso con el store del blog (el mismo fixture que usa test_spec_verdict_over_an_sldb_store en kimun-plugin-specir/tests/test_plugin.py; se copia desde ahí y ese repo no se toca). Comprueba que el número de proposiciones declaradas es igual al número de leídas menos las pendientes, y que los hallazgos de shapes son los mismos en las dos copias.
6. Ensayo sobre una copia del repo specIR (git worktree o cp -r a /tmp/m3f-ensayo) con su store .sldb real. Log en runs/repro/m3f-ensayo.log e informe en runs/repro/m3f-informe.md.
Aclaraciones:
- Forma de cada proposición: (r a b). a y b van como símbolo si son {"term": X} (X tal cual, que ya viene calificado, p. ej. specir.onto/handled-by) y como cadena EDN si son literales, con la misma función edn() que ya usa el script.
- El truco de ns es el de migrate.sh y docs/modelo/migrate.md, sección Cómo escribe. Con la opción --spec, el archivo es kimun/specir/spec.clj, el contexto specir.spec y el require agrega los prefijos que aparezcan en las proposiciones.
- El sujeto es a. La unidad del (do ...) es el sujeto. Si un (do ...) se rechaza, se reintenta forma por forma, y solo las rechazadas van a pendientes, cada una con el mensaje de error del JSON de kimun (ok false).
- declare read --format json trae data.files (con propositions por archivo declarado) y data.read-propositions (lo que leen los readers). Para el spec se usa data.read-propositions.
- Hallazgos: kimun doctor --format json, los de la categoría shapes, comparados como conjunto de (code, doc, detalle). Iguales cierra la tarea. Si hay diferencia, la tarea no se cierra como hecha: se reporta al coordinador con la lista.
- Segunda copia: cp -r de la primera después de declarar; en ella se reescribe kimun.lock.edn solo con specir/onto. El script lo hace solo.

## Validation

_List the checks required before this task can close._

- PYTHONHASHSEED=0 KIMUN_NO_RESIDENT=1 KIMUN_BIN=/home/jp/proyectos/kimun/bin/kimun python -m pytest -q tests/test_migrate.py

## Done When

_Name the observable condition that makes the task complete._

Pasa tests/test_migrate.py. El informe del ensayo sobre la copia de specIR da las proposiciones leídas, declaradas y pendientes (cada pendiente con su error), y los hallazgos de shapes son iguales en las dos copias. Si difieren, la tarea no cierra: la diferencia se reporta al coordinador una por una.

FILE:desk/rituals/phase.md
---
id: ritual-phase
steps: []
tags:
- workspace:desk
---

# Phase ritual for dependency-layer execution

Run one horizontal layer of IR tasks whose prerequisites are satisfied and whose
planned changes do not overlap, then close the layer with integration validation,
pill reconciliation, and next-phase preparation.

Each task in the phase still closes with its own validation and its own commit;
the phase adds the pass that only makes sense once those tasks are integrated.

FILE:desk/rituals/execution.md
---
id: ritual-execution
steps: []
tags:
- workspace:desk
---

# Execution ritual

Review the board, bind the relevant pills, keep scope tight, and implement only the active task for IR.

FILE:desk/rituals/testing.md
---
id: ritual-testing
steps: []
tags:
- workspace:desk
---

# Testing ritual

Run the smallest relevant validation first, then broaden coverage when IR changes shared behavior.

FILE:desk/rituals/closeout.md
---
id: ritual-closeout
steps: []
tags:
- workspace:desk
---

# Closeout ritual

Close a IR task only after validation passes, any durable knowledge from bound pills is linked to an atom when needed, the board is updated, and the final change is ready to commit.

FILE:scripts/migrate.sh
#!/usr/bin/env bash
# migrate.sh: muda a un proyecto kimun los atomos de conocimiento de un checkout de origen
# (deskops en M3b; specIR en M3e).
#
# Uso: scripts/migrate.sh --checkout <checkout de origen> --project <proyecto kimun destino>
#                         [--origen <nombre, por defecto deskops>] [--lista desk/drawer/plans/modelo-coherente/m3-grupos.yaml]
#                         [--onto <ruta del paquete specir/onto>]
#
# --deskops es sinonimo de --checkout. Solo lee el checkout de origen. Escribe en el proyecto con `kimun declare add` (binario: $KIMUN_BIN,
# o `kimun` del PATH) y deja el informe en <proyecto>/kimun/specir/migrate-informe.md.
# Lo que hace y lo que no muda esta en docs/modelo/migrate.md.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MIGRATE_REPO_ROOT="$(dirname "$here")"
export KIMUN_NO_RESIDENT="${KIMUN_NO_RESIDENT:-1}"
exec python3 -I -c 'import sys; exec(compile(open(sys.argv[1], encoding="utf-8").read().split("\n#PY\n", 1)[1], sys.argv[1], "exec"))' "${BASH_SOURCE[0]}" "$@"
#PY
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import yaml

# Tabla de grupos (supuesta mientras JP no la confirme): grupo de la lista -> clase destino.
# Un grupo que no esta aqui no se muda (otro, no se).
GRUPOS = {
    "decisión": "specir.onto/Decision",
    "política": "specir.onto/Guideline",
    "definición": "specir.onto/Term",
    "restricción": "specir.onto/Constraint",
    "estándar": "specir.onto/Constraint",
    "capacidad": "specir.onto/Capability",
}
CONTEXTO = "specir.conocimiento"
ARCHIVO = "kimun/specir/conocimiento.clj"
INFORME = "kimun/specir/migrate-informe.md"
NS = (
    "(ns specir.conocimiento (:require [specir.onto :as s] [vocab.rdf :as rdf] "
    "[vocab.dcterms :as dcterms] [vocab.skos :as skos] [vocab.prov :as prov]))"
)
ONTO_POR_DEFECTO = "/home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto"


def uso(msg=None):
    if msg:
        print(f"migrate.sh: {msg}", file=sys.stderr)
    print("uso: migrate.sh --checkout DIR --project DIR [--origen NOMBRE] [--lista YAML] [--onto DIR]  (--deskops = --checkout)", file=sys.stderr)
    sys.exit(2)


def args():
    a = sys.argv[2:]
    out = {"lista": None, "origen": "deskops", "onto": os.environ.get("SPECIR_ONTO_PATH", ONTO_POR_DEFECTO)}
    i = 0
    while i < len(a):
        k = a[i]
        if k in ("--checkout", "--deskops", "--project", "--lista", "--onto", "--origen") and i + 1 < len(a):
            out["checkout" if k == "--deskops" else k[2:]] = a[i + 1]
            i += 2
        else:
            uso(f"argumento desconocido: {k}")
    for k in ("checkout", "project"):
        if k not in out:
            uso(f"falta --{k}")
    if out["lista"] is None:
        out["lista"] = str(Path(os.environ["MIGRATE_REPO_ROOT"]) / "desk/drawer/plans/modelo-coherente/m3-grupos.yaml")
    return out


def kimun_bin():
    b = os.environ.get("KIMUN_BIN")
    if b and Path(b).is_file():
        return b
    w = shutil.which("kimun")
    if not w:
        uso("no hay binario de kimun ($KIMUN_BIN o kimun en el PATH)")
    return w


def kimun(cwd, *a):
    p = subprocess.run([kimun_bin(), *a, "--format", "json"], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, "KIMUN_NO_RESIDENT": "1"})
    s = p.stdout.find("{")
    if s < 0:
        return {"ok": False, "error": {"message": (p.stderr or p.stdout).strip()[:300]}}
    return json.loads(p.stdout[s:])


def edn(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def term_id(atom):
    t = atom[len("atom-"):] if atom.startswith("atom-") else atom
    # un simbolo no puede empezar con digito: ahi se conserva el prefijo
    return atom if re.match(r"\d", t) else t


def ids_existentes(proj):
    """Ids de los terminos ya declarados en el proyecto (sujetos de rdf/type hacia specir.onto/...)."""
    r = kimun(proj, "declare", "read")
    if not r.get("ok"):
        return set()
    return {p["a"]["term"] for f in r["data"]["files"] for p in f["propositions"]
            if p.get("context") == CONTEXTO and p["r"] == "vocab.rdf/type"
            and str(p["b"].get("term", "") if isinstance(p["b"], dict) else p["b"]).startswith("specir.onto/")}


def add(proj, form):
    r = kimun(proj, "declare", "add", "--to", ARCHIVO, form)
    if r.get("ok"):
        return None
    return (r.get("error") or {}).get("message", "error sin mensaje")


def preparar(proj, onto):
    proj.mkdir(parents=True, exist_ok=True)
    lock = proj / "kimun.lock.edn"
    if not lock.exists():
        lock.write_text(f'[\n {{:id specir/onto :path "{onto}"}}\n]\n', encoding="utf-8")
    f = proj / ARCHIVO
    if f.exists():
        return
    # --context crea el archivo con un (ns ...) sin requires; las formas con rdf/, dcterms/ ...
    # no resuelven sin ellos, asi que se siembra, se completa el ns con kimun edit y se retira la semilla.
    seed = '(relation migrate-semilla "semilla de migrate.sh" {:kind :property})'
    r = kimun(proj, "declare", "add", "--to", ARCHIVO, "--context", CONTEXTO, seed)
    if not r.get("ok"):
        sys.exit(f"no se pudo crear {ARCHIVO}: {r}")
    import hashlib
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    edits = "[{:old %s :new %s}]" % (edn(f"(ns {CONTEXTO})"), edn(NS))
    r = kimun(proj, "edit", ARCHIVO, "--edits", edits, "--expected-hash", h)
    if not r.get("ok"):
        sys.exit(f"no se pudo completar el ns de {ARCHIVO}: {r}")
    r = kimun(proj, "declare", "remove", "--to", ARCHIVO, seed)
    if not r.get("ok"):
        sys.exit(f"no se pudo retirar la semilla: {r}")


def leer_atomo(path):
    txt = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", txt, re.S)
    if not m:
        raise ValueError("sin frontmatter")
    fm = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    secs, cur = {}, None
    for line in body.split("\n"):
        h = re.match(r"## (.+?)\s*$", line)
        if h:
            cur = h.group(1).strip().lower()
            secs[cur] = []
        elif cur is not None:
            secs[cur].append(line)
    secs = {k: "\n".join(v).strip() for k, v in secs.items()}
    t = re.search(r"^# (.+)$", body, re.M)
    title = fm.get("title") or (t.group(1).strip() if t else None)
    return fm, title, secs


def main():
    o = args()
    deskops, proj = Path(o["checkout"]).resolve(), Path(o["project"]).resolve()
    nombre = o["origen"]
    informe = INFORME if nombre == "deskops" else INFORME.replace(".md", f"-{nombre}.md")
    lista = yaml.safe_load(Path(o["lista"]).read_text(encoding="utf-8"))
    t0 = time.time()
    sha = subprocess.run(["git", "-C", str(deskops), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    sucio = subprocess.run(["git", "-C", str(deskops), "status", "--short", "--", "desk/atoms"],
                           capture_output=True, text=True).stdout.strip()
    print(f"{nombre} {deskops} @ {sha}" + (" (con cambios sin commitear en desk/atoms)" if sucio else ""))
    preparar(proj, o["onto"])
    existentes = ids_existentes(proj)

    indice = {}
    for p in sorted((deskops / "desk" / "atoms").rglob("*.md")):
        indice.setdefault(p.stem, p)

    mudados, no_mudados, por_clase = [], [], Counter()
    for fila in lista["atomos"]:
        atom, grupo = fila["atom"], fila["grupo"]
        clase = GRUPOS.get(grupo)
        if clase is None:
            no_mudados.append((atom, f"grupo '{grupo}': la tabla no lo muda"))
            continue
        path = indice.get(atom)
        if path is None:
            no_mudados.append((atom, "no se encuentra desk/atoms/**/%s.md" % atom))
            continue
        try:
            fm, title, secs = leer_atomo(path)
        except Exception as e:  # noqa: BLE001
            no_mudados.append((atom, f"no se puede leer: {e}"))
            continue
        adr = fm.get("atom_type") == "atom.adr" or ("context" in secs and "consequences" in secs)
        texto = secs.get("answer") or (secs.get("decision") if adr else None)
        if not title or not texto:
            no_mudados.append((atom, "falta " + ("el titulo" if not title else "la seccion Answer")))
            continue
        if adr and clase != "specir.onto/Decision":
            clase = "specir.onto/Decision"  # un ADR se muda como Decision
        tid = term_id(atom)
        if tid in existentes:
            no_mudados.append((atom, "ya existe un término con ese id"))
            print(f"NO  {atom}: ya existe un término con ese id", flush=True)
            continue
        ruta = path.relative_to(deskops).as_posix()
        formas = [f"(rdf/type {tid} {clase})", f"(dcterms/title {tid} {edn(title)})"]
        if clase == "specir.onto/Term":
            formas.append(f"(skos/definition {tid} {edn(texto)})")
            formas.append(f"(skos/inScheme {tid} specir.onto/Vocabulario)")
        else:
            formas.append(f"(dcterms/description {tid} {edn(texto)})")
        if adr:
            for sec, rel in (("context", "decision-context"), ("consequences", "decision-consequences")):
                if secs.get(sec):
                    formas.append(f"(specir.onto/{rel} {tid} {edn(secs[sec])})")
        # Origen en PROV-O: el termino deriva de un nodo prov/Entity que es el atomo de deskops;
        # la ruta y el sha quedan como dcterms/identifier de ese nodo.
        origen = f"{nombre}.atoms/{tid}"
        formas.append(f"(prov/wasDerivedFrom {tid} {origen})")
        formas.append(f"(rdf/type {origen} prov/Entity)")
        formas.append(f"(dcterms/identifier {origen} {edn(f'{nombre}:{ruta}@{sha}')})")
        formas.append(f"(specir.onto/spec-status {tid} specir.onto/por-implementar)")
        # `declare add` toma una sola forma y cada llamada evalua el proyecto entero (~5 s): las
        # formas de un atomo van juntas en un (do ...), que entra entero o no entra.
        fallo = add(proj, "(do " + " ".join(formas) + ")")
        if fallo:
            no_mudados.append((atom, fallo))
            print(f"NO  {atom}: {fallo}", flush=True)
        else:
            mudados.append(atom)
            existentes.add(tid)
            por_clase[clase] += 1
            print(f"OK  {clase.split('/')[1]:<10} {tid}  ({time.time() - t0:.0f}s)", flush=True)

    # informe
    L = [f"# Informe de migrate.sh ({nombre})", "",
         f"- {nombre}: `{deskops}` @ `{sha}`" + (" (con cambios sin commitear en desk/atoms)" if sucio else ""),
         f"- lista: `{o['lista']}`", f"- proyecto: `{proj}`",
         f"- duracion: {time.time() - t0:.0f} s", "",
         f"## Mudados: {len(mudados)}", ""]
    L += [f"- {c.split('/')[1]}: {n}" for c, n in sorted(por_clase.items())]
    L += ["", f"## No mudados: {len(no_mudados)}", ""]
    L += [f"- `{a}`: {m}" for a, m in no_mudados] or ["- ninguno"]
    L += ["", f"## De proceso (quedan como pills en {nombre}): {len(lista.get('de_proceso') or [])}", ""]
    L += [f"- `{a}`" for a in lista.get("de_proceso") or []]
    dud = [f for f in lista["atomos"] if f.get("duda") or f.get("segundo_grupo")]
    L += ["", f"## Dudosos para revision de una persona: {len(dud)}", "",
          "Se mudan por su primer grupo; el segundo grupo queda para decidir.", ""]
    nm = {a for a, _ in no_mudados}
    for f in dud:
        L.append(f"- `{f['atom']}`: {f['grupo']} / {f.get('segundo_grupo', '-')}"
                 + ("" if f['atom'] not in nm else " (no mudado)") + f" — {f.get('duda', '')}")
    (proj / informe).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"informe: {proj / informe}")
    print(f"mudados {len(mudados)}, no mudados {len(no_mudados)}, de proceso {len(lista.get('de_proceso') or [])}, "
          f"dudosos {len(dud)}, {time.time() - t0:.0f} s")


main()

FILE:docs/modelo/migrate.md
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

FILE:tests/test_migrate.py
"""scripts/migrate.sh over a minimal fake deskops: a decision, a definition and a process atom
(plus one missing atom), declared into a kimun project armed like the plugin's own tests."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "migrate.sh"
ONTO = Path(
    os.environ.get(
        "SPECIR_ONTO_PATH",
        "/home/jp/proyectos/kimun-plugins/kimun-plugin-specir/packages/specir/onto",
    )
)


def _kimun_bin() -> str | None:
    env = os.environ.get("KIMUN_BIN")
    if env and Path(env).is_file():
        return env
    return shutil.which("kimun")


pytestmark = pytest.mark.skipif(
    _kimun_bin() is None or not ONTO.is_dir(), reason="kimun or the specir onto package is missing"
)

ADR = """---
id: atom-elegimos-el-camino
atom_type: atom.adr
---

# Elegimos el camino

## Context

Habia dos caminos y un plazo.

## Decision

Tomamos el primero, con "comillas" y todo.

## Consequences

El segundo queda para despues.
"""

TERM = """---
id: atom-camino
title: Camino
---

# Camino

## Answer

Una ruta entre dos puntos.
"""

PROCESS = """---
id: atom-rutina
title: Rutina
---

# Rutina

## Answer

Algo que pasa en el proceso.
"""


def _git(cwd: Path, *a: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", *a],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


def _fake_deskops(tmp_path: Path) -> Path:
    d = tmp_path / "deskops"
    (d / "desk" / "atoms" / "sub").mkdir(parents=True)
    (d / "desk" / "atoms" / "atom-elegimos-el-camino.md").write_text(ADR, encoding="utf-8")
    (d / "desk" / "atoms" / "sub" / "atom-camino.md").write_text(TERM, encoding="utf-8")
    (d / "desk" / "atoms" / "atom-rutina.md").write_text(PROCESS, encoding="utf-8")
    _git(d, "init", "-q")
    _git(d, "add", "-A")
    _git(d, "commit", "-q", "-m", "atoms")
    return d


def _lista(tmp_path: Path) -> Path:
    p = tmp_path / "grupos.yaml"
    p.write_text(
        yaml.safe_dump(
            {
                "de_proceso": ["atom-rutina"],
                "atomos": [
                    {"atom": "atom-elegimos-el-camino", "grupo": "decisión"},
                    {"atom": "atom-camino", "grupo": "definición", "segundo_grupo": "política", "duda": "es y no es"},
                    {"atom": "atom-no-esta", "grupo": "política"},
                    {"atom": "atom-vario", "grupo": "otro"},
                ],
            },
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return p


def _project(tmp_path: Path) -> Path:
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "kimun.lock.edn").write_text(f'[\n {{:id specir/onto :path "{ONTO}"}}\n]\n', encoding="utf-8")
    return proj


def test_migrate_declares_knowledge_and_reports(tmp_path: Path) -> None:
    deskops, proj, lista = _fake_deskops(tmp_path), _project(tmp_path), _lista(tmp_path)
    before = _git(deskops, "status", "--short")
    sha = _git(deskops, "rev-parse", "HEAD")
    env = {**os.environ, "KIMUN_BIN": _kimun_bin(), "KIMUN_NO_RESIDENT": "1"}

    run = subprocess.run(
        [str(SCRIPT), "--deskops", str(deskops), "--project", str(proj), "--lista", str(lista)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert run.returncode == 0, run.stdout + run.stderr

    read = subprocess.run(
        [_kimun_bin(), "declare", "read", "--format", "json"], cwd=proj, capture_output=True, text=True, env=env
    )
    out = json.loads(read.stdout[read.stdout.find("{"):])
    assert out["ok"] is True, out
    props = [p for f in out["data"]["files"] for p in f["propositions"]
             if p["context"] == "specir.conocimiento"]
    types = {p["a"]["term"]: p["b"]["term"] for p in props
             if p["r"] == "vocab.rdf/type" and not p["a"]["term"].startswith("deskops.atoms/")}
    assert types == {"elegimos-el-camino": "specir.onto/Decision", "camino": "specir.onto/Term"}
    assert not any("rutina" in json.dumps(p) for p in props)

    by = {(p["a"]["term"], p["r"]): p["b"] for p in props}
    assert by[("camino", "vocab.skos/definition")] == "Una ruta entre dos puntos."
    assert by[("elegimos-el-camino", "vocab.dcterms/description")] == 'Tomamos el primero, con "comillas" y todo.'
    assert by[("elegimos-el-camino", "specir.onto/decision-context")] == "Habia dos caminos y un plazo."
    assert by[("elegimos-el-camino", "specir.onto/decision-consequences")] == "El segundo queda para despues."
    assert by[("camino", "vocab.prov/wasDerivedFrom")] == {"term": "deskops.atoms/camino"}
    assert by[("deskops.atoms/camino", "vocab.rdf/type")] == {"term": "vocab.prov/Entity"}
    assert by[("deskops.atoms/camino", "vocab.dcterms/identifier")] == f"deskops:desk/atoms/sub/atom-camino.md@{sha}"
    assert by[("camino", "vocab.skos/inScheme")] == {"term": "specir.onto/Vocabulario"}
    assert ("elegimos-el-camino", "vocab.skos/inScheme") not in by
    assert not [p for p in props if p["r"] == "vocab.dcterms/source"]
    assert by[("camino", "specir.onto/spec-status")] == {"term": "specir.onto/por-implementar"}

    informe = (proj / "kimun" / "specir" / "migrate-informe.md").read_text(encoding="utf-8")
    assert "## Mudados: 2" in informe
    assert "- Decision: 1" in informe and "- Term: 1" in informe
    assert "## No mudados: 2" in informe
    assert "atom-no-esta" in informe and "no se encuentra" in informe
    assert "atom-vario" in informe and "grupo 'otro'" in informe
    assert "## De proceso (quedan como pills en deskops): 1" in informe and "atom-rutina" in informe
    assert "## Dudosos para revision de una persona: 1" in informe and "atom-camino`: definición / política" in informe

    assert _git(deskops, "status", "--short") == before


def test_migrate_origen_specir_prefixes_the_origin_and_skips_id_clashes(tmp_path: Path) -> None:
    deskops, proj, lista = _fake_deskops(tmp_path), _project(tmp_path), _lista(tmp_path)
    specir = tmp_path / "specir"
    (specir / "desk" / "atoms").mkdir(parents=True)
    (specir / "desk" / "atoms" / "atom-camino.md").write_text(TERM, encoding="utf-8")
    (specir / "desk" / "atoms" / "atom-otro-camino.md").write_text(
        TERM.replace("atom-camino", "atom-otro-camino").replace("Camino", "Otro camino"), encoding="utf-8"
    )
    _git(specir, "init", "-q")
    _git(specir, "add", "-A")
    _git(specir, "commit", "-q", "-m", "atoms")
    sha = _git(specir, "rev-parse", "HEAD")
    lista_specir = tmp_path / "grupos-specir.yaml"
    lista_specir.write_text(
        yaml.safe_dump(
            {
                "de_proceso": [],
                "atomos": [
                    {"atom": "atom-camino", "grupo": "definición"},
                    {"atom": "atom-otro-camino", "grupo": "definición"},
                ],
            },
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    env = {**os.environ, "KIMUN_BIN": _kimun_bin(), "KIMUN_NO_RESIDENT": "1"}
    first = subprocess.run(
        [str(SCRIPT), "--checkout", str(deskops), "--project", str(proj), "--lista", str(lista)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert first.returncode == 0, first.stdout + first.stderr
    second = subprocess.run(
        [str(SCRIPT), "--checkout", str(specir), "--origen", "specir", "--project", str(proj),
         "--lista", str(lista_specir)],
        capture_output=True, text=True, env=env, check=False,
    )
    assert second.returncode == 0, second.stdout + second.stderr

    read = subprocess.run(
        [_kimun_bin(), "declare", "read", "--format", "json"], cwd=proj, capture_output=True, text=True, env=env
    )
    out = json.loads(read.stdout[read.stdout.find("{"):])
    assert out["ok"] is True, out
    props = [p for f in out["data"]["files"] for p in f["propositions"] if p["context"] == "specir.conocimiento"]
    by = {(p["a"]["term"], p["r"]): p["b"] for p in props}
    assert by[("otro-camino", "vocab.prov/wasDerivedFrom")] == {"term": "specir.atoms/otro-camino"}
    assert by[("specir.atoms/otro-camino", "vocab.dcterms/identifier")] == (
        f"specir:desk/atoms/atom-otro-camino.md@{sha}"
    )
    # the clash keeps what came first: deskops
    assert by[("camino", "vocab.prov/wasDerivedFrom")] == {"term": "deskops.atoms/camino"}
    assert ("specir.atoms/camino", "vocab.rdf/type") not in by

    informe = (proj / "kimun" / "specir" / "migrate-informe-specir.md").read_text(encoding="utf-8")
    assert "## Mudados: 1" in informe and "## No mudados: 1" in informe
    assert "atom-camino`: ya existe un término con ese id" in informe

FILE:instruccion
Cold-bundle de la tarea task-mc-m3f-migrate-sh-declara-los-nodos-y-relaciones-del-spec-y-kimun-da-el-mismo-veredicto: con el TaskDoc, los rituales del Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual y da el DRY-RUN sin ejecutar nada.
