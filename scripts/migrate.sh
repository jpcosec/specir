#!/usr/bin/env bash
# migrate.sh: muda a un proyecto kimun los atomos de conocimiento de un checkout de origen
# (deskops en M3b; specIR en M3e).
#
# Uso: scripts/migrate.sh --checkout <checkout de origen> --project <proyecto kimun destino>
#                         [--origen <nombre, por defecto deskops>] [--lista desk/drawer/plans/modelo-coherente/m3-grupos.yaml]
#                         [--onto <ruta del paquete specir/onto>]
#        scripts/migrate.sh --spec --project <copia de un proyecto kimun con el store de sldb y specir/readers en su lock>
#
# --spec (M3f) no muda atomos: toma las proposiciones que los readers sacan del store y las declara en
# kimun/specir/spec.clj, y compara los hallazgos de shapes de doctor antes y despues (ver docs/modelo/migrate.md).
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
    print("uso: migrate.sh --checkout DIR --project DIR [--origen NOMBRE] [--lista YAML] [--onto DIR]  (--deskops = --checkout)\n"
          "     migrate.sh --spec --project DIR", file=sys.stderr)
    sys.exit(2)


def args():
    a = sys.argv[2:]
    out = {"lista": None, "origen": "deskops", "onto": os.environ.get("SPECIR_ONTO_PATH", ONTO_POR_DEFECTO)}
    i = 0
    if "--spec" in a:
        a.remove("--spec")
        out["spec"] = True
    while i < len(a):
        k = a[i]
        if k in ("--checkout", "--deskops", "--project", "--lista", "--onto", "--origen") and i + 1 < len(a):
            out["checkout" if k == "--deskops" else k[2:]] = a[i + 1]
            i += 2
        else:
            uso(f"argumento desconocido: {k}")
    for k in (("project",) if out.get("spec") else ("checkout", "project")):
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


ARCHIVO_SPEC = "kimun/specir/spec.clj"
CONTEXTO_SPEC = "specir.spec"
INFORME_SPEC = "kimun/specir/migrate-informe-spec.md"


def prefijos(props):
    """Los ns (prefijos de simbolos calificados) que aparecen en las proposiciones, en orden estable."""
    out = set()
    for p in props:
        for x in (p["r"], p["a"].get("term") if isinstance(p["a"], dict) else None,
                  p["b"].get("term") if isinstance(p["b"], dict) else None):
            if x and "/" in x:
                out.add(x.rsplit("/", 1)[0])
    return sorted(out)


def preparar_archivo(proj, archivo, contexto, ns):
    """Crea archivo con su (ns ...) completo: el truco de `preparar` (semilla, kimun edit, retirar la semilla)."""
    f = proj / archivo
    if f.exists():
        return
    seed = '(relation migrate-semilla "semilla de migrate.sh" {:kind :property})'
    r = kimun(proj, "declare", "add", "--to", archivo, "--context", contexto, seed)
    if not r.get("ok"):
        sys.exit(f"no se pudo crear {archivo}: {r}")
    import hashlib
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    edits = "[{:old %s :new %s}]" % (edn(f"(ns {contexto})"), edn(ns))
    r = kimun(proj, "edit", archivo, "--edits", edits, "--expected-hash", h)
    if not r.get("ok"):
        sys.exit(f"no se pudo completar el ns de {archivo}: {r}")
    r = kimun(proj, "declare", "remove", "--to", archivo, seed)
    if not r.get("ok"):
        sys.exit(f"no se pudo retirar la semilla: {r}")


def termino(x):
    """Un termino {"term": X} va como simbolo; un literal, como EDN. None si no se puede escribir."""
    if isinstance(x, dict):
        t = x.get("term")
        return t if isinstance(t, str) and t and not re.search(r'[\s()\[\]{}",;`~^@\\]', t) else None
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return json.dumps(x)
    if isinstance(x, str):
        return edn(x)
    return None


def hallazgos_shapes(proj):
    """Los hallazgos de shapes de `kimun doctor` como conjunto de (code, doc, detail)."""
    r = kimun(proj, "doctor")
    data = r.get("data") or (r.get("error") or {}).get("data")
    if not data or "by-severity" not in data:
        sys.exit(f"doctor no dio hallazgos en {proj}: {r}")
    return {(f["code"], f["doc"], f["detail"]) for items in data["by-severity"].values() for f in items
            if f["category"] == "shapes"}


def main_spec(o):
    proj = Path(o["project"]).resolve()
    t0 = time.time()
    lock = proj / "kimun.lock.edn"
    if not lock.is_file() or "specir/readers" not in lock.read_text(encoding="utf-8"):
        uso("--spec pide un proyecto con kimun.lock.edn que incluya specir/readers (la copia con el store)")
    if (proj / ARCHIVO_SPEC).exists():
        uso(f"{ARCHIVO_SPEC} ya existe en el proyecto: --spec se corre sobre una copia sin declarar")
    print(f"spec {proj}", flush=True)
    r = kimun(proj, "declare", "read")
    if not r.get("ok"):
        sys.exit(f"declare read fallo: {r}")
    leidas = r["data"]["read-propositions"]
    antes = hallazgos_shapes(proj)
    print(f"leidas {len(leidas)}, hallazgos de shapes antes: {len(antes)} ({time.time() - t0:.0f}s)", flush=True)

    # proposiciones unicas, agrupadas por sujeto en orden de aparicion
    vistas, por_sujeto, pendientes, n_unicas, repetidas = set(), {}, [], 0, 0
    for p in leidas:
        a, b = termino(p["a"]), termino(p["b"])
        forma = f"({p['r']} {a} {b})" if a and b and "/" in p["r"] else None
        if forma is None:
            pendientes.append((json.dumps({k: p[k] for k in ("r", "a", "b")}, ensure_ascii=False),
                               "no se puede escribir como forma"))
            continue
        if forma in vistas:
            repetidas += 1  # la misma proposicion leida dos veces: ya esta declarada
            continue
        vistas.add(forma)
        por_sujeto.setdefault(a, []).append(forma)
        n_unicas += 1
    ns = ("(ns %s (:require %s))" % (CONTEXTO_SPEC, " ".join(f"[{x} :as {x}]" for x in prefijos(leidas))))
    preparar_archivo(proj, ARCHIVO_SPEC, CONTEXTO_SPEC, ns)

    declaradas = repetidas
    for sujeto, formas in por_sujeto.items():
        def intentar(f):
            r = kimun(proj, "declare", "add", "--to", ARCHIVO_SPEC, f)
            return None if r.get("ok") else (r.get("error") or {}).get("message", "error sin mensaje")
        fallo = intentar("(do " + " ".join(formas) + ")") if len(formas) > 1 else intentar(formas[0])
        if fallo is None:
            declaradas += len(formas)
        elif len(formas) == 1:
            pendientes.append((formas[0], fallo))
            print(f"NO  {formas[0]}: {fallo}", flush=True)
        else:
            for f in formas:  # el (do ...) no entro: se reintenta forma por forma
                m = intentar(f)
                if m is None:
                    declaradas += 1
                else:
                    pendientes.append((f, m))
                    print(f"NO  {f}: {m}", flush=True)
        print(f"OK  {sujeto} ({time.time() - t0:.0f}s)", flush=True)

    # segunda copia: la primera ya declarada, con el lock solo con specir/onto (sin readers)
    sin = proj.parent / (proj.name + "-sin-readers")
    if sin.exists():
        shutil.rmtree(sin)
    shutil.copytree(proj, sin)
    (sin / "kimun.lock.edn").write_text(f'[\n {{:id specir/onto :path "{o["onto"]}"}}\n]\n', encoding="utf-8")
    despues = hallazgos_shapes(sin)

    solo_antes, solo_despues = sorted(antes - despues), sorted(despues - antes)
    iguales = not solo_antes and not solo_despues
    L = ["# Informe de migrate.sh --spec", "", f"- proyecto: `{proj}`", f"- copia sin readers: `{sin}`",
         f"- duracion: {time.time() - t0:.0f} s", "",
         f"## Proposiciones: leidas {len(leidas)}, unicas {n_unicas} (repetidas {repetidas}), declaradas {declaradas}, pendientes {len(pendientes)}", ""]
    L += ["## Pendientes", ""]
    L += [f"- `{f}`: {m}" for f, m in pendientes] or ["- ninguna"]
    L += ["", "## Pendientes por error", ""]
    for m, n in Counter(m for _, m in pendientes).most_common():
        L.append(f"- {n} x {m}")
    if not pendientes:
        L.append("- ninguno")
    L += ["", f"## Hallazgos de shapes: antes {len(antes)}, despues {len(despues)}: " + ("IGUALES" if iguales else "DIFIEREN"), ""]
    L += [f"- solo antes: {c} / {d} / {t}" for c, d, t in solo_antes]
    L += [f"- solo despues: {c} / {d} / {t}" for c, d, t in solo_despues]
    for c, d, t in sorted(antes & despues):
        L.append(f"- igual: {c} / {d} / {t}")
    (proj / INFORME_SPEC).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"informe: {proj / INFORME_SPEC}")
    print(f"leidas {len(leidas)}, declaradas {declaradas}, pendientes {len(pendientes)}, "
          f"shapes {'iguales' if iguales else 'DIFIEREN'}, {time.time() - t0:.0f} s")
    sys.exit(0 if iguales else 1)


def main():
    o = args()
    if o.get("spec"):
        main_spec(o)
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
    # Ninguno se pierde en silencio: un atomo del checkout que la lista no nombra se lista aca.
    nombrados = ({f["atom"] for f in lista["atomos"]} | set(lista.get("de_proceso") or [])
                 | set(lista.get("retirados_desde_el_inventario") or []))
    sin_fila = sorted(a for a in indice if a not in nombrados)
    L += ["", f"## Sin fila en la lista (no se mudan hasta tener grupo): {len(sin_fila)}", ""]
    L += [f"- `{a}`" for a in sin_fila] or ["- ninguno"]
    dud = [f for f in lista["atomos"] if f.get("duda") or f.get("segundo_grupo")]
    L += ["", f"## Dudosos para revision de una persona: {len(dud)}", "",
          "Se mudan por su primer grupo; el segundo grupo queda para decidir.", ""]
    nm = {a for a, _ in no_mudados}
    for f in dud:
        L.append(f"- `{f['atom']}`: {f['grupo']} / {f.get('segundo_grupo', '-')}"
                 + ("" if f['atom'] not in nm else " (no mudado)") + f" — {f.get('duda', '')}")
    (proj / informe).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"informe: {proj / informe}")
    print(f"mudados {len(mudados)}, no mudados {len(no_mudados)}, sin fila {len(sin_fila)}, de proceso {len(lista.get('de_proceso') or [])}, "
          f"dudosos {len(dud)}, {time.time() - t0:.0f} s")


main()
