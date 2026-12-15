"""Install the skill alongside a second local dependency and replay its lock."""

import shutil
import subprocess
from pathlib import Path

import pytest


def check_deployment(workspace: Path, package: Path, name: str) -> None:
    source = package / ".apm/skills" / name / "SKILL.md"
    installed = workspace / ".agents/skills" / name / "SKILL.md"
    assert installed.read_bytes() == source.read_bytes()


@pytest.mark.apm
def test_frozen_replay(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APM_HOME", str(tmp_path / "apm-home"))
    producer = tmp_path / "producer"
    consumer = tmp_path / "consumer"
    replay = tmp_path / "replay"
    for repo in (producer, consumer, replay):
        subprocess.run(["git", "init", "-q", repo], check=True)

    package = producer / "review-adr/src/review-adr"
    shutil.copytree(Path(__file__).resolve().parents[1] / "src/review-adr", package)
    # A second local dependency ending in src catches the collision in APM #6544.
    other = producer / "other/src"
    skill = other / ".apm/skills/review-other/SKILL.md"
    skill.parent.mkdir(parents=True)
    (other / "apm.yml").write_text(
        "name: review-other\nversion: 0.1.0\ndescription: A second local skill.\n",
        encoding="utf-8",
    )
    skill.write_text(
        "---\nname: review-other\ndescription: Exercise a second local package.\n---\n\n# Review\n",
        encoding="utf-8",
    )
    (consumer / "apm.yml").write_text(
        """name: test-consumer
version: 0.1.0
targets: [agent-skills]
dependencies:
    apm:
        - path: ../producer/review-adr/src/review-adr
        - path: ../producer/other/src
""",
        encoding="utf-8",
    )

    subprocess.run(["apm", "install", "--no-frozen"], cwd=consumer, check=True)
    lock = (consumer / "apm.lock.yaml").read_bytes()
    for filename in ("apm.yml", "apm.lock.yaml"):
        shutil.copyfile(consumer / filename, replay / filename)
    subprocess.run(["apm", "install", "--frozen"], cwd=replay, check=True)
    for workspace in (consumer, replay):
        check_deployment(workspace, package, "review-adr")
        check_deployment(workspace, other, "review-other")
    assert (replay / "apm.lock.yaml").read_bytes() == lock

    source = package / ".apm/skills/review-adr/SKILL.md"
    original = source.read_bytes()
    source.write_bytes(original + b"\nCheck the scope.\n")
    failed = subprocess.run(
        ["apm", "install", "--frozen"], cwd=replay, capture_output=True, text=True
    )
    assert failed.returncode != 0
    assert "content differs from its locked snapshot" in failed.stdout + failed.stderr
    assert (replay / "apm.lock.yaml").read_bytes() == lock
    assert (replay / ".agents/skills/review-adr/SKILL.md").read_bytes() == original

    subprocess.run(["apm", "install", "--no-frozen"], cwd=replay, check=True)
    subprocess.run(["apm", "install", "--frozen"], cwd=replay, check=True)
    check_deployment(replay, package, "review-adr")
    check_deployment(replay, other, "review-other")
