"""Verify the workspace's locked local skill deployments."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.apm
def test_workspace_install(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APM_HOME", str(tmp_path / "apm-home"))
    workspace = tmp_path / "workspace"
    subprocess.run(["git", "init", "-q", workspace], check=True)
    for filename in ("apm.yml", "apm.lock.yaml", ".gitignore"):
        shutil.copyfile(ROOT / filename, workspace / filename)

    skills = ("review-adr", "review-docs")
    for name in skills:
        package = Path(name) / "src" / name
        shutil.copytree(ROOT / package, workspace / package)

    subprocess.run(["apm", "install", "--frozen"], cwd=workspace, check=True)
    for name in skills:
        deployed = Path(".agents/skills") / name / "SKILL.md"
        source = ROOT / name / "src" / name / ".apm/skills" / name / "SKILL.md"
        assert (workspace / deployed).read_bytes() == source.read_bytes()
        subprocess.run(
            ["git", "check-ignore", "-q", deployed], cwd=workspace, check=True
        )
    subprocess.run(["apm", "audit", "--ci"], cwd=workspace, check=True)
    assert (workspace / "apm.lock.yaml").read_bytes() == (
        ROOT / "apm.lock.yaml"
    ).read_bytes()
