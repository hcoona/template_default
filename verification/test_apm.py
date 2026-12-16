"""Verify the workspace's locked local skill and hook deployments."""

import json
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
    for name in (*skills, "protect-inputs"):
        package = Path(name) / "src" / name
        shutil.copytree(ROOT / package, workspace / package)

    subprocess.run(["apm", "install", "--frozen"], cwd=workspace, check=True)
    for name in skills:
        source = ROOT / name / "src" / name
        deployed = workspace / ".agents/skills" / name
        expected = {"SKILL.md", "apm.yml"}
        assert {p.name for p in deployed.iterdir()} == expected
        for filename in expected:
            file = deployed / filename
            assert file.read_bytes() == (source / filename).read_bytes()
            subprocess.run(
                ["git", "check-ignore", "-q", file.relative_to(workspace)],
                cwd=workspace,
                check=True,
            )
    check_hooks(workspace)
    subprocess.run(["apm", "audit", "--ci"], cwd=workspace, check=True)
    assert (workspace / "apm.lock.yaml").read_bytes() == (
        ROOT / "apm.lock.yaml"
    ).read_bytes()


def check_hooks(workspace: Path) -> None:
    def deployed(path: str) -> dict:
        subprocess.run(["git", "check-ignore", "-q", path], cwd=workspace, check=True)
        return json.loads((workspace / path).read_text(encoding="utf-8"))

    copilot = deployed(".github/hooks/protect-inputs-originals.json")
    codex = deployed(".codex/hooks.json")
    agy = deployed(".agents/hooks.json")
    (entry,) = copilot["hooks"]["preToolUse"]
    assert {"edit", "create", "apply_patch", "bash"} <= set(entry["matcher"].split("|"))
    (patch,) = codex["hooks"]["PreToolUse"]
    assert set(patch["matcher"].split("|")) == {"Edit", "Write", "Bash"}
    (tools,) = agy["apm"]["PreToolUse"]
    assert set(tools["matcher"].split("|")) == {
        "edit_file",
        "write_file",
        "run_command",
    }
    (codex_hook,) = patch["hooks"]
    (agy_hook,) = tools["hooks"]
    for hook in (entry, codex_hook, agy_hook):
        assert hook["command"] == "mise run --quiet --raw protect-inputs"
