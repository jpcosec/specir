"""M2c-2: after an extraction the project's git shows nothing of what was extracted, and `specir impact`
answers the same as when the extracted documents are not ignored (they stay on disk either way)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from extraction import new_project

from specir.extract import extract
from specir.extract.write import IGNORED_PATHS
from specir.impact import work_documents_for_files

FILES = ["blog/models.py", "blog/views.py", "blog/serializers.py", "blog/urls.py"]


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True)
    return done.stdout


def gitignore_lines(root: Path) -> list[str]:
    """The lines of the project's `.gitignore` (`sldb stores init` writes its own); none without one."""
    path = root / ".gitignore"
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def committed_project(base: Path) -> Path:
    root = new_project(base, "ignored")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")
    return root


def test_extracted_and_anchors_stay_out_of_git(tmp_path: Path) -> None:
    root = committed_project(tmp_path)
    extract(root)
    assert (root / "specir" / "extracted").exists() and (root / "specir" / "anchors").exists()
    status = git(root, "status", "--porcelain", "--untracked-files=all")
    assert not [line for line in status.splitlines() if "specir/extracted/" in line or "specir/anchors/" in line], status
    lines = gitignore_lines(root)
    assert all(path in lines for path in IGNORED_PATHS)
    extract(root)  # a second pass adds nothing more
    assert gitignore_lines(root) == lines
    assert git(root, "ls-files", ".sldb/store.yaml").strip() == ".sldb/store.yaml"


def test_outside_git_nothing_is_written(tmp_path: Path) -> None:
    root = new_project(tmp_path, "plain")
    extract(root)
    assert not any(path in gitignore_lines(root) for path in IGNORED_PATHS)


def test_impact_is_the_same_with_the_extracted_ignored(tmp_path: Path) -> None:
    ignored = committed_project(tmp_path / "a")
    plain = new_project(tmp_path / "b", "ignored")  # an identical copy outside git: nothing is ignored
    extract(ignored)
    extract(plain)
    assert all(path in gitignore_lines(ignored) for path in IGNORED_PATHS)
    assert not any(path in gitignore_lines(plain) for path in IGNORED_PATHS)
    answers = {}
    for name, root in (("ignored", ignored), ("plain", plain)):
        answers[name] = work_documents_for_files(root / ".sldb", FILES, stores=[], pythonpath=None)
    assert answers["ignored"]["nodes"], "the extraction must anchor some node to the files"
    assert answers["ignored"] == answers["plain"]
