FILE:desk/tasks/task-el-test-de-about-no-supone-un-tmp-vacio.md
---
sldb:
  by: agent
  at: '2026-12-17T20:08:38Z'
  authority: generated
  via: create_document
id: task-el-test-de-about-no-supone-un-tmp-vacio
status: draft
summary: ''
tags:
- topic:ui-model
current_node: ritual-execution
history: []
references: []
depends_on: []
pills:
- pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
- pill-guardrail-pruebas-por-nivel
files:
- tests/visual/test_cli.py
pointers: []
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# el test de about no supone un tmp vacio

## Rationale

_Explain why this task exists or the business driver behind it._

El fallo que queda de la suite completa (T7): test_about_names_the_commands_of_specir_and_sldb supone que no hay un store de sldb sobre su carpeta temporal, y en robocop2 otro programa dejó uno en /tmp/.sldb.

## Goal

_Describe the concrete result this task must produce._

El test pasa haya o no un store por encima de su carpeta temporal.

## Scope

_State what is in scope and what is out of scope._

tests/visual/test_cli.py. Fuera: borrar el store de /tmp, que no es de specIR, y cambiar el comando about, que informa bien lo que encuentra.

## Implementation Path

_Outline the expected implementation route or affected surface._

La salida está en runs/repro/ui-t7-store-en-tmp.log. En test_about_names_the_commands_of_specir_and_sldb, reemplazar la línea assert f"no .sldb store above {tmp_path}" in r.output por: store = find_spec_store(tmp_path), importada de sldb.api dentro del test como hace about en src/specir/cli.py; y assert (str(store) if store else f"no .sldb store above {tmp_path}") in r.output. El resto del test no cambia. Para probar el caso con store: crear una carpeta vacía, inicializarle un store con sldb stores init --path CARPETA y correr el test con --basetemp CARPETA/pt.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/visual/test_cli.py -k about
- el mismo comando con --basetemp dentro de una carpeta que tiene un store

## Done When

_Name the observable condition that makes the task complete._

El test pasa en los dos casos: sin store por encima y con uno.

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

FILE:desk/contexts/pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo.md
---
sldb:
  by: agent
  at: '2026-11-12T01:22:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-sin-mocks-ni-datos-fabricados-detenerse-ante-un-bloqueo
status: active
summary: Mandato anti-mock para toda tarea de código de specIR.
# e.g., language:python, library:pydantic
tags:
- workspace:desk
- system:specir
---

# Guardrail: sin mocks ni datos fabricados; detenerse ante un bloqueo

## What

_Define the context or guardrail this pill carries._

El entregable no contiene mocks, stubs, constantes falsas, no-ops, datos fabricados ni atajos TODO. Las pruebas validan la salida real contra un store, fixture o golden real, no contra literales que duplican la respuesta esperada.

## Why

_Explain why this context matters for safe execution._

Un cierre verde con datos falsos oculta que la capacidad no existe; el valor de specIR es que el grafo refleje el sistema real.

## When

_Describe when an agent should apply this pill._

En toda tarea de código, durante la implementación y la validación.

## Where

_Name the files, surfaces, or scope this pill applies to._

src/specir/, tests/ y tests/fixtures/.

## How

_Describe the correct way to apply this guidance._

Las pruebas corren contra un store SLDB de prueba real y contra fixtures que son aplicaciones o specs reales. Si una dependencia real no está disponible, el ejecutor se detiene y reporta el bloqueo.

## How Not

_Describe the shortcut or failure mode to avoid._

No simular SLDB, el SDK de MCP ni una aplicación de fixture; no escribir pruebas que solo comparan con un literal inline; no marcar como hecho algo que solo está esbozado.

FILE:desk/contexts/pill-guardrail-pruebas-por-nivel.md
---
sldb:
  by: agent
  at: '2026-12-17T14:21:49Z'
  authority: generated
  via: create_document
# pill-xxx
id: pill-guardrail-pruebas-por-nivel
status: active
summary: La micro corre solo su test; la suite completa corre una vez al cerrar la
  fase.
# e.g., language:python, library:pydantic
tags:
- topic:pruebas
pointers: []
---

# Guardrail: pruebas por nivel

## What

_Define the context or guardrail this pill carries._

Una microtarea valida con el archivo de test que toca. La suite completa corre una sola vez, en la integración de la fase.

## Why

_Explain why this context matters for safe execution._

El 2026-12-16 en antonia-lab cada micro corrió todo y en cinco horas se integraron 2 de 16 pantallas.

## When

_Describe when an agent should apply this pill._

Al redactar la Validation y al ejecutar una micro.

## Where

_Name the files, surfaces, or scope this pill applies to._

El campo Validation de las tareas y las fases del Board.

## How

_Describe the correct way to apply this guidance._

Correr el comando de Validation tal cual. Los tests de Python de specIR usan el Python de anaconda y PYTHONHASHSEED=0.

## How Not

_Describe the shortcut or failure mode to avoid._

No copiar en una micro el Done When de su macro. No correr la suite completa en una micro. No usar el .venv del repo: tiene un sldb viejo.

FILE:tests/visual/test_cli.py
"""The `specir` command (IR13d): spec2viz's `tests/test_cli.py` ported, the correspondence table and the
agent skill.

- Ported from spec2viz (revision 2de1056), over the same fixtures (`fixtures/spec2viz/`) and on the same
  top-level aliases spec2viz's tests call: `test_validate_*`, `test_render_*`, `test_schema_*`,
  `test_help_mentions_taxonomy_groups_and_renderers` and `test_catalog_schema_stdout`.
  (`catalog build` and its alias are retired: the catalog is seen in surface and published
  by `specir catalog export`; see `tests/test_catalog_export_cli.py`.) The help says
  "Top-level aliases ... remain available" where spec2viz said "Legacy top-level commands remain
  available". The render cases on `diagram render`, the provenance header and the API ones are IR12's
  (`test_render_commands.py`).
- `docs/spec2viz/correspondencia-cli.md` covers exactly the command tree of spec2viz's CLI, and every
  equivalent it names answers `--help` with the options it names (sldb's commands run as a separate
  process; sldb's API functions are called on a builtin).
- `skills/use-specir/SKILL.md` names only commands that exist (each is invoked with `--help`) and no
  spec2viz command."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from specir.cli import ALIASES, main

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CORPUS = HERE / "fixtures" / "spec2viz"
FIXTURES = CORPUS / "tests" / "fixtures"
EXAMPLES = CORPUS / "examples"
CORRESPONDENCE = REPO / "docs" / "spec2viz" / "correspondencia-cli.md"
SKILL = REPO / "skills" / "use-specir" / "SKILL.md"
SLDB = str(Path(sys.executable).with_name("sldb"))
runner = CliRunner()

sys.path.insert(0, str(REPO / "tests"))


# ── validate ──────────────────────────────────────────────────────────────────


def test_specir_defines_no_validate_command():
    """SV-K16, SV-K21, SV-K26 and SV-K29 are `sldb notations validate` (specIR retired its own)."""
    assert "validate" not in main.commands and "validate" not in ALIASES
    assert "validate" not in main.commands["diagram"].commands
    for args in (["validate", "x.yml"], ["diagram", "validate", "x.yml"]):
        r = runner.invoke(main, args)
        assert r.exit_code == 2 and "No such command" in r.output
    r = runner.invoke(main, ["--help"])
    assert not re.search(r"^\s+validate\b", r.output, flags=re.M)
    p = subprocess.run([SLDB, "notations", "validate", str(FIXTURES / "state.quotation.yml")], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    p = subprocess.run([SLDB, "notations", "validate", str(FIXTURES / "invalid" / "unknown_node.yml")], capture_output=True, text=True)
    assert p.returncode == 1, p.stdout


# ── render (top-level alias) ──────────────────────────────────────────────────


def _render(*args: str):
    return runner.invoke(main, ["render", *args])


@pytest.mark.parametrize(
    ("name", "output"),
    [
        ("sequence.create-quotation.yml", "sequence.create-quotation.puml"),
        ("matrix.quotation-view.yml", "matrix.quotation-view.vega.json"),
        ("state.quotation.yml", "state.quotation.puml"),
        ("activity.validation.yml", "activity.validation.puml"),
        ("deployment.runtime.yml", "deployment.runtime.puml"),
        ("component.quotation.yml", "component.quotation.mmd"),
    ],
)
def test_render_each_type(tmp_path, name, output):
    """spec2viz's test_render_sequence, _matrix, _state, _activity, _deployment and _component."""
    r = _render(str(FIXTURES / name), "--out", str(tmp_path))
    assert r.exit_code == 0, r.output
    assert (tmp_path / output).exists()


def test_render_override(tmp_path):
    r = _render(str(FIXTURES / "sequence.create-quotation.yml"), "--out", str(tmp_path), "--renderer", "mermaid")
    assert r.exit_code == 0
    assert (tmp_path / "sequence.create-quotation.mmd").exists()


def test_render_backend_alias(tmp_path):
    r = _render(str(FIXTURES / "state.quotation.yml"), "--out", str(tmp_path), "--backend", "mermaid")
    assert r.exit_code == 0
    assert (tmp_path / "state.quotation.mmd").exists()


def test_render_multiple(tmp_path):
    r = _render(str(FIXTURES / "sequence.create-quotation.yml"), str(FIXTURES / "state.quotation.yml"), "--out", str(tmp_path))
    assert r.exit_code == 0
    assert (tmp_path / "sequence.create-quotation.puml").exists()
    assert (tmp_path / "state.quotation.puml").exists()


def test_render_invalid_fails(tmp_path):
    r = _render(str(FIXTURES / "invalid" / "unknown_node.yml"), "--out", str(tmp_path))
    assert r.exit_code != 0


def test_render_d2(tmp_path):
    r = _render(str(FIXTURES / "component.quotation.yml"), "--out", str(tmp_path), "--renderer", "d2")
    assert r.exit_code == 0
    assert (tmp_path / "component.quotation.d2").exists()


def test_render_removed_html_renderers_are_rejected(tmp_path):
    for name in ("antonia-html", "tree", "graph"):
        r = _render(str(FIXTURES / "sequence.create-quotation.yml"), "--out", str(tmp_path), "--renderer", name)
        assert r.exit_code != 0, name


def test_render_json_reflection_artifact(tmp_path):
    r = _render(str(EXAMPLES / "reflection" / "canonical.yml"), "--out", str(tmp_path), "--renderer", "json")
    assert r.exit_code == 0
    assert (tmp_path / "canonical.artifact.json").exists()


def test_the_render_alias_writes_what_diagram_render_writes(tmp_path):
    for renderer in ("plantuml", "mermaid", "d2"):
        a, b = tmp_path / f"alias-{renderer}", tmp_path / f"group-{renderer}"
        spec = str(FIXTURES / "component.quotation.yml")
        assert runner.invoke(main, ["render", spec, "--out", str(a), "--renderer", renderer]).exit_code == 0
        assert runner.invoke(main, ["diagram", "render", spec, "--out", str(b), "--renderer", renderer]).exit_code == 0
        [fa], [fb] = sorted(a.iterdir()), sorted(b.iterdir())
        assert fa.name == fb.name and fa.read_bytes() == fb.read_bytes()


# ── lint (top-level alias) ────────────────────────────────────────────────────


def test_lint_alias_matches_diagram_lint(tmp_path):
    good = tmp_path / "good.mmd"
    good.write_text("graph TD\nA-->B\n", encoding="utf-8")
    bad = tmp_path / "bad.mmd"
    bad.write_text("graph TD\nA[<b>x</b>]-->B\n", encoding="utf-8")
    spec = str(FIXTURES / "state.quotation.yml")
    for args in ([str(good)], [str(bad)], [spec], [str(good), str(bad)]):
        alias, group = runner.invoke(main, ["lint", *args]), runner.invoke(main, ["diagram", "lint", *args])
        assert (alias.exit_code, alias.output) == (group.exit_code, group.output), args
    assert runner.invoke(main, ["lint", str(good)]).exit_code == 0
    assert runner.invoke(main, ["lint", spec]).exit_code == 0


# ── schema ────────────────────────────────────────────────────────────────────


def test_schema_stdout():
    r = runner.invoke(main, ["schema", "--type", "sequence"])
    assert r.exit_code == 0
    assert '"title": "SequenceDiagram"' in r.output


def test_schema_outfile(tmp_path):
    out = tmp_path / "schema.json"
    r = runner.invoke(main, ["schema", "--type", "state", "--out", str(out)])
    assert r.exit_code == 0
    assert out.exists()


def test_schema_diagram_store_stdout():
    r = runner.invoke(main, ["schema", "--type", "diagram-store"])
    assert r.exit_code == 0
    assert '"title": "DiagramStoreEnvelope"' in r.output
    assert '"diagram_store"' in r.output


def test_schema_invalid_type_fails():
    r = runner.invoke(main, ["schema", "--type", "unknown"])
    assert r.exit_code != 0


def test_catalog_schema_stdout():
    r = runner.invoke(main, ["catalog", "schema"])
    assert r.exit_code == 0
    assert '"title": "DiagramStoreEnvelope"' in r.output


# ── help and about ────────────────────────────────────────────────────────────


def test_help_mentions_taxonomy_groups_and_renderers():
    r = runner.invoke(main, ["--help"])
    assert r.exit_code == 0
    assert "diagram" in r.output
    assert "catalog" in r.output
    assert "Top-level aliases (render, lint, schema) remain available" in r.output
    flat = " ".join(r.output.split())
    assert "catalog compose" in flat and "catalog export" in flat  # dónde se ve el catálogo

    r = runner.invoke(main, ["render", "--help"])
    assert r.exit_code == 0
    for name in ["plantuml", "mermaid", "vega", "d2", "bpmn", "json"]:
        assert name in r.output
    assert "antonia-html" not in r.output

    r = runner.invoke(main, ["diagram", "--help"])
    assert r.exit_code == 0
    assert "render" in r.output
    assert "validate" not in r.output
    assert "schema" in r.output

    r = runner.invoke(main, ["catalog", "--help"])
    assert r.exit_code == 0
    assert "compose" in r.output and "export" in r.output
    assert "build" not in r.output
    assert "schema" in r.output


def test_every_alias_stands_for_a_group_command_with_the_same_parameters():
    for alias, target in ALIASES.items():
        group, name = target.split()
        a, g = main.commands[alias], main.commands[group].commands[name]
        assert [p.opts for p in a.params] == [p.opts for p in g.params], alias


def test_about_names_the_commands_of_specir_and_sldb(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    r = runner.invoke(main, ["about"])
    assert r.exit_code == 0, r.output
    assert f"no .sldb store above {tmp_path}" in r.output
    named = {}
    for line in r.output.splitlines():
        line = re.sub(r"^\d\. ", "", line.strip())
        if line.startswith(("specir ", "sldb ")):
            words, options = _command_and_options(line)
            named.setdefault(" ".join(words), set()).update(options)
    assert {"sldb notations validate", "specir diagram render", "specir diagram lint", "specir catalog compose",
            "specir catalog export", "sldb notations sync", "sldb notations from-graph", "sldb notations view"} <= set(named)
    assert "spec2viz diagram" not in r.output and "spec2viz catalog" not in r.output
    for command, options in named.items():
        _assert_answers_help(command.split(), sorted(options))


def test_about_shows_the_store_above_the_current_directory(tmp_path, monkeypatch):
    subprocess.run(["timeout", "120", SLDB, "stores", "init", "--path", str(tmp_path)], check=True, capture_output=True)
    (tmp_path / "docs").mkdir()
    monkeypatch.chdir(tmp_path / "docs")
    r = runner.invoke(main, ["about"])
    assert r.exit_code == 0 and f"store            : {tmp_path / '.sldb'}" in r.output


# ── catalog build is retired ──────────────────────────────────────────────────

# `specir catalog build` (and its `build` alias) no longer exist: the catalog is seen in
# surface, which mounts the composition `specir catalog compose` writes, and published as a
# static site by `specir catalog export`. Those behaviors are `tests/test_catalog_export_cli.py`
# and `tests/test_catalog_compose_cli.py`; the help/about tests above pin where the catalog
# is seen.


# ── the correspondence table ──────────────────────────────────────────────────


def correspondence_rows() -> list[list[str]]:
    return [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in CORRESPONDENCE.read_text(encoding="utf-8").splitlines()
        if line.startswith("| SV-K")
    ]


def _command_and_options(text: str) -> tuple[list[str], list[str]]:
    """`specir diagram render --renderer --out` -> (["specir", "diagram", "render"], ["--renderer", "--out"])."""
    words, options, done = [], [], False
    for token in text.split():
        token = token.strip("[]")
        if token.startswith("-"):
            options.append(token)
            done = True
        elif not done and re.fullmatch(r"[a-z][a-z0-9-]*", token):
            words.append(token)
        else:
            done = True
    return words, options


def _assert_answers_help(words: list[str], options: list[str]) -> None:
    if words[0] == "specir":
        r = runner.invoke(main, [*words[1:], "--help"])
        assert r.exit_code == 0, f"{' '.join(words)}: {r.output}"
        output = r.output
    else:
        assert words[0] == "sldb", words
        p = subprocess.run(["timeout", "120", SLDB, *words[1:], "--help"], capture_output=True, text=True)
        assert p.returncode == 0, f"{' '.join(words)}: {p.stderr}"
        output = p.stdout
    for option in options:
        assert re.search(rf"(?<![\w-]){re.escape(option)}(?![\w-])", output), f"{' '.join(words)} has no {option}"


def test_the_table_has_one_row_per_command_id():
    ids = [row[0] for row in correspondence_rows()]
    assert sorted(ids) == [f"SV-K{n:02d}" for n in range(1, 31)]


def test_every_equivalent_of_the_table_answers_its_help():
    checked = 0
    for row in correspondence_rows():
        equivalent = re.match(r"`([^`]+)`", row[3]).group(1)
        words, options = _command_and_options(equivalent)
        _assert_answers_help(words, options)
        checked += 1
    assert checked == 30


def test_specir_defines_no_command_the_table_gives_to_sldb():
    for row in correspondence_rows():
        command = re.fullmatch(r"`([^`]+)`", row[1]).group(1)
        if row[3].startswith("`sldb"):
            path = command.split()[1:]
            group = main
            for part in path[:-1]:
                group = group.commands.get(part)
                if group is None:
                    break
            assert group is None or path[-1] not in getattr(group, "commands", {}), f"specir duplicates {command}"


# ── the agent skill ───────────────────────────────────────────────────────────


def skill_commands() -> set[str]:
    """Every `specir ...`/`sldb ...` the skill names: inline code spans and lines of its code blocks."""
    text = SKILL.read_text(encoding="utf-8")
    found = set()
    blocks = re.findall(r"```[a-z]*\n(.*?)```", text, flags=re.DOTALL)
    for block in blocks:
        for line in block.splitlines():
            for part in line.split("->"):
                part = part.strip()
                if part.startswith(("specir ", "sldb ")):
                    found.add(part)
    prose = re.sub(r"```[a-z]*\n.*?```", "", text, flags=re.DOTALL)
    found |= {span for span in re.findall(r"`([^`\n]+)`", prose) if span.startswith(("specir ", "sldb "))}
    return found


def test_the_skill_names_only_commands_that_exist():
    commands = skill_commands()
    assert len(commands) > 20
    seen = set()
    for command in sorted(commands):
        words, options = _command_and_options(command)
        key = (tuple(words), tuple(options))
        if key in seen:
            continue
        seen.add(key)
        _assert_answers_help(words, options)
    named = {" ".join(words) for words, _ in seen}
    assert {"specir about", "specir diagram render", "sldb notations validate", "specir diagram lint", "specir catalog compose",
            "specir catalog export", "specir catalog schema", "sldb notations sync", "sldb notations from-graph", "sldb serve",
            "specir ux dictionary", "specir ux coverage", "specir mcp"} <= named


def test_the_skill_names_no_spec2viz_command():
    text = SKILL.read_text(encoding="utf-8")
    assert not re.search(r"(?m)^\s*(python -m )?spec2viz[ .]", text)
    assert not re.search(r"`(python -m )?spec2viz[ .][^`]*`", text)
    assert re.search(r"^name: use-specir$", text, flags=re.MULTILINE)

FILE:instruccion
Cold-bundle de la tarea task-el-test-de-about-no-supone-un-tmp-vacio: con el TaskDoc, los rituales enrutados por el Board, las pills ligadas, los átomos ligados y los archivos que el TaskDoc nombra, reformula el encargo, lista ambigüedades con cita textual del input y da el DRY-RUN sin ejecutar nada. No ejecutes nada.

Sección de validación del TaskDoc:
- python -m pytest -q tests/visual/test_cli.py -k about
- el mismo comando con --basetemp dentro de una carpeta que tiene un store

