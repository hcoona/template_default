"""Exercise CI-001 to CI-003 on local merges and native runner observations."""

import shutil
import subprocess
from pathlib import Path

import pytest

from scripts import ci

ROOT = Path(__file__).resolve().parents[1]


def commit(root: Path, message: bytes, *parents: str) -> str:
    tree = ci.git(root, "write-tree").decode().strip()
    return (
        subprocess.check_output(
            [
                "git",
                "-c",
                "user.name=CI",
                "-c",
                "user.email=ci@example.invalid",
                "commit-tree",
                tree,
                *(arg for parent in parents for arg in ("-p", parent)),
            ],
            cwd=root,
            input=message,
        )
        .decode()
        .strip()
    )


@pytest.mark.parametrize("format_name", ["sha1", "sha256"])
def test_merge_messages(git_worktree: Path, tmp_path: Path, format_name: str) -> None:
    root = git_worktree / "pull request"
    subprocess.run(
        ["git", "init", "-q", f"--object-format={format_name}", root], check=True
    )
    for file in ("hk.pkl", "pyproject.toml", "uv.lock", ".gitignore"):
        shutil.copyfile(ROOT / file, root / file)
    shutil.copytree(
        ROOT / "scripts", root / "scripts", ignore=shutil.ignore_patterns("__pycache__")
    )
    ci.git(root, "add", ".")
    shared = commit(root, b"excluded shared ancestor")
    base = commit(root, b"excluded target commit", shared)
    bad = commit(root, b"missing prefix", shared)
    wrong_title = commit(root, b"fix: correct the Title", bad)
    valid = "fix: Check the Entire Message\n\n原文\r\nLast line".encode()
    head = commit(root, valid, wrong_title)
    merge = commit(root, b"excluded merge message", base, head)
    ci.git(root, "switch", "-q", "--detach", merge)
    ci.check_checkout(root, merge)
    # All commits share a tree. Only the requested merge supplies the candidate.
    with pytest.raises(ValueError, match="HEAD"):
        ci.check_checkout(root, head)
    with pytest.raises(ValueError, match="parents"):
        ci.incoming(root, head, base)
    commits = ci.incoming(root, base, head)
    assert sorted(commits) == sorted([bad, wrong_title, head])
    verdict = ci.Verdict()
    path = tmp_path / "saved message"
    ci.messages(root, path, [bad, wrong_title, head], verdict)
    assert path.read_bytes() == valid
    assert verdict.failures == {f"message {bad}", f"message {wrong_title}"}
    assert not verdict.gaps
    assert verdict.finish() == 1

    (root / "new file").touch()
    with pytest.raises(ValueError, match="local changes"):
        ci.check_checkout(root, merge)


def test_empty_and_shallow_history(git_worktree: Path, tmp_path: Path) -> None:
    head = commit(git_worktree, b"base already contains this commit")
    base = commit(git_worktree, b"target", head)
    merge = commit(git_worktree, b"merge", base, head)
    ci.git(git_worktree, "update-ref", "HEAD", merge)
    assert ci.incoming(git_worktree, base, head) == []
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "-q", "--depth=1", git_worktree.as_uri(), shallow], check=True
    )
    with pytest.raises(ValueError, match="Full history"):
        ci.incoming(shallow, base, head)


@pytest.mark.parametrize(
    ("reports", "failures", "gaps"),
    [
        ([("b", "passed"), ("a", "passed"), ("b", "passed")], set(), set()),
        ([("a", "passed"), ("a", "passed")], set(), {"b"}),
        ([("a", "failed")], {"a"}, {"b"}),
        ([("a", "passed"), ("b", "skipped")], set(), {"b"}),
        ([("a", "passed"), ("b", "failed")], {"b"}, set()),
        ([("a", "passed"), ("a", "failed"), ("b", "passed")], {"a"}, {"a"}),
        ([("a", "passed"), ("c", "passed")], set(), {"b", "c"}),
    ],
)
def test_coverage(
    reports: list[tuple[str, str]], failures: set[str], gaps: set[str]
) -> None:
    verdict = ci.Verdict()
    verdict.coverage("suite", ["a", "b"], reports)
    assert verdict.failures == {f"suite {item}" for item in failures}
    assert verdict.gaps == {f"suite {item}" for item in gaps}
    assert verdict.finish() == int(bool(failures or gaps))


def test_exit_and_required_work_are_separate() -> None:
    verdict = ci.Verdict()
    verdict.exit("empty", 0)
    verdict.coverage("empty", [], [])
    verdict.coverage("failed", ["a"], [("a", "passed")])
    verdict.exit("failed", 1)
    with verdict.checking("missing"):
        raise FileNotFoundError()
    assert verdict.gaps == {"empty selection", "missing"}
    assert verdict.failures == {"failed"}


def test_pytest_reports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capfd: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PYTHONPATH", str(ROOT))
    monkeypatch.setenv("PYTEST_ADDOPTS", "-k example")
    (tmp_path / "test_sample.py").write_text(
        """import pytest

@pytest.mark.tlc
def test_example():
    print("Failures: simulated")

@pytest.mark.parametrize("number", [1, 2])
def test_value(number):
    if number == 2:
        pytest.skip()
""",
        encoding="utf-8",
    )
    verdict = ci.Verdict()
    ci.pytest_suites(tmp_path, tmp_path, verdict)
    assert not verdict.failures
    assert verdict.gaps == {"repository test_sample.py::test_value[2] call"}
    assert "Failures: simulated" not in capfd.readouterr().out


def test_incomplete_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYTHONPATH", str(ROOT))
    (tmp_path / "pytest.ini").write_text(
        '[pytest]\nmarkers = tlc\naddopts = -k "not omitted"\n', encoding="utf-8"
    )
    (tmp_path / "test_skipped.py").write_text(
        'import pytest\npytest.skip("unavailable", allow_module_level=True)\n',
        encoding="utf-8",
    )
    (tmp_path / "test_selected.py").write_text(
        """import pytest

def test_regular():
    pass

@pytest.mark.tlc
def test_model():
    pass

def test_omitted():
    pass
""",
        encoding="utf-8",
    )
    verdict = ci.Verdict()
    ci.pytest_suites(tmp_path, tmp_path, verdict)
    assert not verdict.failures
    assert verdict.gaps == {
        "pytest selection test_skipped.py",
        "pytest selection test_selected.py::test_omitted",
    }
    assert verdict.finish() == 1
