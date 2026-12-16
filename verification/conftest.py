"""Shared fixtures for tests that need their own Git worktree."""

import os
import subprocess
from pathlib import Path

import pytest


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
