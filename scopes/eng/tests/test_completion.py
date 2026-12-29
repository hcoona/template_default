"""ENG-015: local facts and verification of one explicitly identified publication."""

import json
import os
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from repo.scripts import assessment
from repo.tests.agent_case import prepare, publish, query
from repo.tests.tlc import expect_invariant, expect_states, run_tlc
from repo.tests.worktrees import ROOT, install_tool
from scopes.eng.tests.test_impact import OLD, call, git
from scopes.eng.tests.test_impact import prepare as impact_workspace

ENG = ROOT / "scopes/eng"


def rebind(publication, edit):
    path = publication.path
    data = json.loads(path.read_bytes())
    edit(data)
    path.write_bytes(assessment.encode(data) + b"\n")
    publication.digest = assessment.digest(path.read_bytes())


def test_status_without_publication(
    git_worktree: Path, eng_assembly: Path, monkeypatch: pytest.MonkeyPatch
):
    root = git_worktree
    base = impact_workspace(root)
    (root / OLD).write_text("pending")
    monkeypatch.setenv("ENG_AGENT_HANDOFF", str(root / "unused"))
    result = query(root, eng_assembly, base)
    assert result["status"] == "ok" and result["completion"]["dirty"]
    assert result["completion"]["job"] == {"state": "not-observed"}
    assert result["completion"]["review"] == {"state": "not-observed"}
    for args in (
        ["agent", "status", "--base", base, "--handoff", "unused"],
        ["verify", "report", "missing", "--base", base],
    ):
        invalid = subprocess.run(
            ["dotnet", eng_assembly, *args], cwd=root, capture_output=True, timeout=30
        )
        assert invalid.returncode == 2 and not invalid.stdout
    assert query(root, eng_assembly, "missing-base")["status"] == "incomplete"
    (root / "unowned").touch()
    assert query(root, eng_assembly, base)["status"] == "incomplete"


def select_merge(root, publication, request, kind):
    base, head = request["base"], request["head"]
    tree = git(root, "rev-parse", (base if kind == "tree" else head) + "^{tree}")
    a, b = (head, base) if kind == "parents" else (base, head)
    wrong = git(root, "commit-tree", tree, "-p", a, "-p", b, "-m", "different")
    publication.candidate = wrong

    # Even a consistently delivered publication for another merge cannot
    # describe this clean source. Keep seals consistent for this contrast.
    def switch(data):
        order = data["assessment"]["order"]
        decision = data["assessment"]["decision"]
        for value in (data["request"], order["request"], decision["request"]):
            value["candidate"] = wrong
        data["impact"]["subject"]["checkout"] = wrong
        order["sections"]["impact"] = assessment.digest(
            assessment.encode(data["impact"])
        )
        decision["orderHash"] = assessment.digest(assessment.encode(order))
        body = {
            k: v for k, v in data.items() if k not in {"assessment", "failures", "gaps"}
        }
        decision["evidenceHash"] = assessment.digest(assessment.encode(body))

    rebind(publication, switch)


@pytest.mark.tlc
def test_completion_oracle(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    trace = tmp_path / "cases"
    expect_states(
        run_tlc(
            ENG,
            tmp_path,
            "CompletionOracle",
            "CompletionOracle",
            participants=(ROOT / "repo",),
            trace=trace,
        ),
        49,
        branches=1,
    )
    profiles = "pass local missing retry edit newHead wrongBase parents tree bytes exit receipt failure gap both"
    remaining = {(s, 0) for s in profiles.split()} | {("retry", 1), ("edit", 1)}
    request, plan = prepare(root, eng_assembly)
    base, head = request["base"], request["head"]
    for row in trace.read_text().splitlines():
        kind, later, job, ok, failed, gap = json.loads("[" + row[2:-2] + "]")
        remaining.remove((kind, later))
        label = kind + str(later)
        git(root, "switch", "-q", "--detach", request["candidate"])
        order = request | {"attempt": label}
        plan["impact"]["subject"]["attempt"] = label
        publication = publish(root, eng_assembly, tmp_path / label, order, plan, kind)
        git(root, "switch", "-q", "--detach", head)
        if kind == "retry" and later:
            publication.attempt = "next"
        if kind == "edit" and later:
            (root / "scopes/Price/price.py").write_text("def price(): return 3\n")
        if kind == "newHead":
            git(root, "commit", "-qm", "another", "--allow-empty")
        if kind in ("parents", "tree"):
            select_merge(root, publication, order, kind)
        if kind == "bytes":
            with publication.path.open("ab") as f:
                f.write(b" ")
        if kind == "exit":
            publication.exit = 1
        if kind == "receipt":
            rebind(publication, lambda d: d["assessment"].update(admitted=False))
        if kind == "missing":
            publication.path.unlink()
        actual = query(
            root,
            eng_assembly,
            head if kind == "wrongBase" else base,
            None if kind == "local" else publication,
        )
        item = actual["completion"]
        assert item["job"]["state"] == job, (row, actual)
        assert item["review"] == {"state": "not-observed"}
        assert item["state"] == ("idle" if kind == "wrongBase" else "changed")
        assert {(x["owner"], x["id"]) for x in item["manual"]} == {
            (".", "PRICE-001"),
            ("scopes/Price", "PRICE-001"),
        }
        assert item["steps"] == list(plan["plan"]["steps"])
        assert bool(item["job"].get("failures")) == bool(failed)
        assert bool(item["job"].get("gaps")) == bool(gap)
        assert (actual["status"] == "ok") == bool(ok)
        if not ok:
            assert actual["status"] == (
                "failed" if failed and not gap else "incomplete"
            )
        if job == "matched":
            observed = item["job"]
            assert observed["request"] == order
            assert observed["exit"] == int(failed or gap)
            assert observed["passed"] == (not (failed or gap))
            assert observed["failures"] == (["files"] if failed else [])
            assert observed["gaps"] == (["missing observation"] if gap else [])
            assert (
                observed["processes"] > 1 and observed["selections"]["repository"] == 6
            )
        else:
            assert "passed" not in item["job"]
        if kind == "edit" and later:
            git(root, "restore", "scopes/Price/price.py")
    assert not remaining


@pytest.mark.tlc
@pytest.mark.parametrize(
    "fault", ["AdoptRetry", "TrustSource", "TrustJobExit", "RequirePublication"]
)
def test_completion_mutant(tmp_path: Path, fault: str):
    expect_invariant(
        run_tlc(
            ENG, tmp_path, "CompletionOracle", fault, participants=(ROOT / "repo",)
        ),
        "ExactStatus",
    )


def test_publication_binding(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    request, plan = prepare(root, eng_assembly)
    baseline = publish(root, eng_assembly, tmp_path / "original", request, plan)
    git(root, "switch", "-q", "--detach", request["head"])
    base = request["base"]
    assert query(root, eng_assembly, base, baseline)["status"] == "ok"
    for name, edit in {
        "invocation": lambda d: d["assessment"]["decision"].update(invocation="0" * 32),
        "order": lambda d: d["assessment"]["order"].update(assemblyHash="f" * 64),
        "evidence": lambda d: d["outcomes"]["repository"].clear(),
        "summary": lambda d: d["assessment"]["decision"]["checks"].pop("files"),
        "conflict": lambda d: d["assessment"]["decision"].update(failures=["files"]),
        "outer": lambda d: d.update(gaps=["publication"]),
        "selection": lambda d: d["request"].update(attempt="other"),
        "exit": lambda d: d["assessment"].update(exit=False),
    }.items():
        publication = replace(baseline, path=tmp_path / name)
        shutil.copyfile(baseline.path, publication.path)
        rebind(publication, edit)
        result = query(root, eng_assembly, base, publication)
        assert (
            result["status"] == "incomplete"
            and result["completion"]["job"]["state"] != "matched"
        ), name

    for other in (
        replace(baseline, head=base),
        replace(baseline, candidate=request["head"]),
        replace(baseline, digest="0" * 64),
    ):
        assert query(root, eng_assembly, base, other)["status"] == "incomplete"
    bad = tmp_path / "duplicate"
    # Duplicate only an outer summary, leaving the sealed body and verdict intact.
    original = baseline.path.read_bytes()
    assert original.startswith(b"{") and json.loads(original)["gaps"] == []
    bad.write_bytes(b'{"gaps":[],' + original[1:])
    malformed = replace(baseline, path=bad, digest=assessment.digest(bad.read_bytes()))
    assert query(root, eng_assembly, base, malformed)["status"] == "incomplete"
    git(root, "update-index", "--assume-unchanged", "scopes/Price/price.py")
    assert query(root, eng_assembly, base, baseline)["status"] == "incomplete"


def test_installed_status(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    request, plan = prepare(root, eng_assembly)
    publication = publish(
        root, eng_assembly, tmp_path / "observed", request, plan, "both"
    )
    git(root, "switch", "-q", "--detach", request["head"])
    tool = install_tool(
        ROOT, tmp_path / "private", Path("scopes/eng/src/eng.csproj"), "eng"
    )
    caller = root / "repo"
    assert query(caller, tool, "HEAD", installed=True)["completion"]["state"] == "idle"
    observed = query(caller, tool, request["base"], publication, installed=True)
    assert observed == query(caller, eng_assembly, request["base"], publication)
    item = observed["completion"]
    assert item["review"]["state"] == "not-observed"
    assert item["job"]["failures"] == ["files"] and item["job"]["gaps"] == [
        "missing observation"
    ]
    raw = (root / "scopes/Price/price.py").read_bytes()
    (root / "scopes/Price/price.py").write_bytes(raw + b"\n")
    git(root, "add", ".")
    (root / "scopes/Price/price.py").write_bytes(raw)
    answer = query(caller, tool, request["base"], publication, installed=True)
    assert (
        answer["completion"]["dirty"]
        and answer["completion"]["job"]["state"] == "stale"
    )
    pending = query(caller, tool, "HEAD", installed=True)["completion"]
    assert pending["changedPaths"] == 1 and pending["dirty"]
    # The repository decision also points to its own review harness.
    assert {(r["owner"], r["id"]): set(r["reasons"]) for r in pending["affected"]} == {
        (".", "PRICE-001"): {"harness"},
        ("scopes/Price", "PRICE-001"): {"scope", "reference"},
    }
    git(root, "restore", "--staged", ".")
    if os.name == "posix":
        publication.path.unlink()
        os.mkfifo(publication.path)
        assert (
            query(caller, tool, request["base"], publication, installed=True)["status"]
            == "incomplete"
        )


@pytest.mark.parametrize("lost", ["failures", "gaps"])
def test_upstream_finding(
    tmp_path: Path, git_worktree: Path, eng_assembly: Path, lost: str
):
    root = git_worktree
    request, plan = prepare(root, eng_assembly)
    publication = publish(root, eng_assembly, tmp_path / "both", request, plan, "both")
    git(root, "switch", "-q", "--detach", request["head"])

    def conceal(data):
        assert data["findings"] == {
            "failures": ["files"],
            "gaps": ["missing observation"],
        }
        # Rebind the publication to model a contradiction before the caller
        # took the outer digest. The upstream evidence remains untouched.
        decision = data["assessment"]["decision"]
        data[lost] = []
        decision[lost] = []
        for item in decision["checks"].values():
            item[lost] = []

    rebind(publication, conceal)
    answer = query(root, eng_assembly, request["base"], publication)
    assert answer["completion"]["job"]["state"] == "unavailable", answer


def test_aliased_publication(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    request, plan = prepare(root, eng_assembly)
    publication = publish(root, eng_assembly, tmp_path / "delivery", request, plan)
    git(root, "switch", "-q", "--detach", request["head"])
    alias = tmp_path / "other"
    parent = tmp_path / "linked-parent"
    parent.symlink_to(publication.path.parent, target_is_directory=True)
    nested = replace(publication, path=parent / publication.path.name)
    assert query(root, eng_assembly, request["base"], nested)["status"] == "incomplete"
    alias.hardlink_to(publication.path)
    assert (
        query(root, eng_assembly, request["base"], publication)["status"]
        == "incomplete"
    )
    alias.unlink()
    alias.symlink_to(publication.path)
    linked = replace(publication, path=alias)
    assert query(root, eng_assembly, request["base"], linked)["status"] == "incomplete"
    assert query(root, eng_assembly, request["base"], publication)["status"] == "ok"


@pytest.mark.parametrize("to_directory", [True, False])
def test_staged_file_directory_replacement(
    git_worktree: Path, eng_assembly: Path, to_directory: bool
):
    root = git_worktree
    base = impact_workspace(root)
    path = root / OLD
    child = path / "item.txt"
    path.unlink()
    path.mkdir()
    child.write_text("item")
    git(root, "add", "-A")
    if not to_directory:
        git(root, "commit", "-qm", "test: Start With a Directory")
        base = git(root, "rev-parse", "HEAD")
        child.unlink()
        path.rmdir()
        path.write_text("replacement")
        git(root, "add", "-A")
    summary = query(root, eng_assembly, base)["completion"]
    assert summary["dirty"] and summary["state"] == "changed"
    assert summary["changedPaths"] == 2
    assert any(
        row["owner"] == str(path.parent.relative_to(root))
        for row in summary["affected"]
    )


def test_index_only_changes(git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    base = impact_workspace(root)
    pending = "scopes/Spare/price.py"
    new = "scopes/Spare/staged only\nnew.txt"
    prior = (root / pending).read_bytes()
    (root / pending).write_bytes(prior + b"\n")
    (root / new).touch()
    git(root, "add", pending, new)
    (root / pending).write_bytes(prior)
    (root / new).unlink()
    assert not git(root, "diff", base, "--name-only")
    result = query(root, eng_assembly, base)["completion"]
    assert result["state"] == "changed" and result["dirty"]
    assert result["changedPaths"] == 2
    assert any(
        row["owner"] == "scopes/Spare"
        and row["id"] == "PRICE-001"
        and row["references"] == [pending]
        for row in result["affected"]
    )
    plan = call(root, eng_assembly, "plan", "--base", base)
    assert plan["impact"]["changes"] == []
    assert plan["impact"]["pending"] == [pending, new]
    assert plan["impact"]["current"]["requirements"] == result["affected"]
    assert "pending-without-site" in result["unknowns"]
    git(root, "restore", "--staged", ".")
    assert query(root, eng_assembly, base)["completion"]["state"] == "idle"


def test_distinct_changed_paths(git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    base = impact_workspace(root)
    git(root, "rm", "-q", "--cached", OLD)
    plan = call(root, eng_assembly, "plan", "--base", base)
    assert sorted((c["path"], c["status"]) for c in plan["impact"]["changes"]) == [
        (OLD, "?"),
        (OLD, "D"),
    ]
    result = query(root, eng_assembly, base)
    assert result["status"] == "ok" and result["completion"]["dirty"]
    assert result["completion"]["changedPaths"] == 1
