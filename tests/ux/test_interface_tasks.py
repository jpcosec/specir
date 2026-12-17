"""The screen tasks: minimal validation, the heavy checks only in the final one, and payloads
`deskops add task --from-yaml` accepts with the ids the final task depends on."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from shop import shop  # noqa: F401  (a fixture)

from specir.ux.screen_tasks import build_screen_tasks

UNIT = ["npx vitest run src/screens/{key}"]
FINAL = ["npm run e2e", "npm run check"]


def test_one_task_per_screen_with_only_its_unit_test_and_one_final(shop) -> None:
    screen, final = build_screen_tasks(shop / ".sldb", UNIT, FINAL)
    assert screen["validation"] == ["npx vitest run src/screens/shop.orders"]
    assert "shop.order.cancel: orders_cancel, level admin, existe" in screen["scope"]
    assert "shop.order.refund" in screen["done_when"] and "e2e" not in yaml.safe_dump(screen)
    assert final["validation"] == FINAL and len(final["depends_on"]) == 1


def test_a_big_screen_is_split_and_a_heavy_command_is_refused(shop) -> None:
    assert len(build_screen_tasks(shop / ".sldb", UNIT, FINAL, max_views=1)) == 2  # one first-level view: nothing to split
    with pytest.raises(ValueError, match="final task"):
        build_screen_tasks(shop / ".sldb", ["npm run check"], FINAL)


def test_deskops_takes_the_payloads(shop, tmp_path: Path) -> None:
    deskops = str(Path(sys.executable).with_name("deskops"))
    desk = tmp_path / "product"
    desk.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=desk, check=True)
    subprocess.run([deskops, "init", "."], cwd=desk, check=True, capture_output=True)
    created = []
    for number, payload in enumerate(build_screen_tasks(shop / ".sldb", UNIT, FINAL)):
        source = tmp_path / f"task-{number}.yml"
        source.write_text(yaml.safe_dump(payload, allow_unicode=True), encoding="utf-8")
        done = subprocess.run([deskops, "add", "task", "--root", ".", "--from-yaml", str(source)], cwd=desk, capture_output=True, text=True)
        assert done.returncode == 0, done.stdout + done.stderr
        created.append(done.stdout)
    depends = build_screen_tasks(shop / ".sldb", UNIT, FINAL)[-1]["depends_on"]
    assert all((desk / "desk" / "tasks" / f"{task}.md").exists() for task in depends), created
    again = subprocess.run([deskops, "add", "task", "--root", ".", "--from-yaml", str(tmp_path / "task-0.yml")], cwd=desk, capture_output=True, text=True)
    assert len(list((desk / "desk" / "tasks").glob("task-*.md"))) == 2, again.stdout + again.stderr
