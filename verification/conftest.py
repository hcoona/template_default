"""Shared fixtures for tests that need their own Git worktree."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def git_worktree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    root = tmp_path / "working copy"
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    return root


@pytest.fixture
def apm_workspace(
    git_worktree: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    monkeypatch.setenv("APM_HOME", str(tmp_path / "apm-home"))
    for filename in ("apm.yml", "apm.lock.yaml", ".gitignore"):
        shutil.copyfile(ROOT / filename, git_worktree / filename)
    for name in ("review-adr", "review-docs", "protect-inputs"):
        package = Path(name) / "src" / name
        shutil.copytree(ROOT / package, git_worktree / package)
    subprocess.run(["apm", "install", "--frozen"], cwd=git_worktree, check=True)
    return git_worktree
