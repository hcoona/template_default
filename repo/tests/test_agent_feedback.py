"""PLATFORM-011. Exercise real sessions, dirty state, bounded feedback and native JSON."""

import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from repo.tests.tlc import expect_invariant, expect_states, run_tlc
from repo.tests.worktrees import ROOT
from scopes.eng.tests.test_impact import commit, git


def event(root, client, session, *, start=False, active=False, turn="1"):
    name = "SessionStart" if start else "Stop"
    data: dict[str, object]
    if client == "agy":
        data = dict(
            hookEventName=name, conversationId=session, rootConversationId=session
        )
        if not start:
            data.update(
                executionNum=int(active),
                terminationReason="NO_TOOL_CALL",
                continuationActive=active,
                fullyIdle=True,
            )
    else:
        if client == "copilot":
            data = dict(sessionId=session)
            if not start:
                data["stopReason"] = "end_turn"
        else:
            data = dict(hook_event_name=name, session_id=session)
            if not start:
                data.update(turn_id=turn, last_assistant_message="DO NOT ECHO")
        if start:
            data["source"] = "new" if client == "copilot" else "startup"
        else:
            data["stop_hook_active"] = active
    return {**data, "cwd": str(root)}


def hook(root, tool, cache, event, *, start=False, extra=None):
    op = "start" if start else "stop"
    env = {k: v for k, v in os.environ.items() if not k.startswith("ENG_AGENT_")}
    env.update({"XDG_CACHE_HOME": str(cache)}, **(extra or {}))
    data = event if isinstance(event, bytes) else json.dumps(event).encode()
    return subprocess.run(
        ["dotnet", tool, "agent", "hook", op],
        cwd=root,
        env=env,
        input=data,
        capture_output=True,
        timeout=25,
    )


def control(
    root,
    tool,
    cache,
    client,
    session,
    *,
    start=False,
    active=False,
    turn="1",
    extra=None,
    **updates,
):
    msg = event(root, client, session, start=start, active=active, turn=turn) | updates
    result = hook(root, tool, cache, msg, start=start, extra=extra)
    assert result.returncode == 0 and not result.stderr, result
    decision = json.loads(result.stdout)
    if "reason" not in decision:
        assert decision == (
            {"decision": "allow"} if client == "agy" and not start else {}
        )
        return 0
    assert not start and set(decision) == {"decision", "reason"}
    assert decision["decision"] == ("continue" if client == "agy" else "block")
    reason = decision["reason"]
    assert (
        reason.startswith("ENG-STOP") and "incomplete" in reason and len(reason) <= 640
    )
    assert "DO NOT ECHO" not in reason and "VERBATIM" not in reason
    return 1


def history(root, tool, home, kind):
    client = (
        "codex" if kind == "sameTurn" else "agy" if kind == "cancelled" else "copilot"
    )
    cache = home / "cache"
    extra = {}
    file = root / "VERBATIM"
    file.write_text("A")
    commit(root)
    if kind in ("pinned", "restored"):
        extra = {"ENG_AGENT_BASE": git(root, "rev-parse", "HEAD")}
        file.write_text("B")
        if kind == "pinned":
            commit(root)
    if kind == "existing":
        file.write_text("C")

    def invoke(**changes):
        return control(root, tool, cache, client, kind, extra=extra, **changes)

    if kind == "missing":
        # Resume cannot silently make the current HEAD the original base.
        msg = event(root, client, kind, start=True) | {"source": "resume"}
        result = hook(root, tool, cache, msg, start=True)
        assert result.returncode in (0, 1)
        out = [invoke()]
        file.write_text("C")
        return out + [invoke()]
    assert not invoke(start=True)
    if kind == "restored":
        git(root, "restore", file.name)
    if kind in ("idle", "pinned", "restored"):
        return [invoke()]
    if kind == "existing":
        out = [invoke()]
        file.write_text("B")
        return out + [invoke()]
    if kind == "untracked":
        (root / "added é\nfile").write_text("new")
    elif kind == "message":
        git(root, "commit", "-qm", "new", "--allow-empty")
    elif kind == "hidden":
        git(root, "update-index", "--assume-unchanged", file.name)
    else:
        file.write_text("B")
        if kind in ("commit", "resumed"):
            commit(root)
        if kind == "index":
            git(root, "add", ".")
            file.write_text("A")
        if kind == "resumed":
            assert not invoke(start=True, source="resume")
        if kind == "cancelled":
            return [invoke(terminationReason="USER_CANCELED")]
    out = [invoke()]
    if kind == "duplicate":
        out.append(invoke())
    if kind in ("duplicate", "sameTurn", "active"):
        file.write_text("C")
        out.append(invoke(active=kind == "active"))
        if kind == "duplicate":
            file.write_text("B")
            out.append(invoke())
        if kind == "sameTurn":
            out.append(invoke(turn="2"))
    return out


@pytest.mark.tlc
@pytest.mark.usefixtures("git_worktree")
def test_feedback_oracle(tmp_path: Path, eng_assembly: Path):
    trace = tmp_path / "expected"
    expect_states(
        run_tlc(
            ROOT / "repo",
            tmp_path,
            "FeedbackOracle",
            "FeedbackOracle",
            trace=trace,
        ),
        54,
        branches=1,
    )
    remaining = set(
        "idle existing commit message index untracked duplicate resumed missing hidden active cancelled sameTurn pinned restored".split()
    )
    for row in trace.read_text().splitlines():
        kind, replies = json.loads(row.replace("<<", "[").replace(">>", "]"))
        remaining.remove(kind)
        home = tmp_path / kind
        root = home / "checkout"
        subprocess.run(
            ["git", "init", "-q", "-b", "main", "--object-format=sha256", root],
            check=True,
        )
        assert history(root, eng_assembly, home, kind) == replies, kind
    assert not remaining


@pytest.mark.tlc
@pytest.mark.parametrize(
    "fault",
    [
        "RebaseOnResume",
        "RepeatContinuation",
        "RepeatNotice",
        "IgnoreTurn",
        "IgnoreWork",
    ],
)
def test_feedback_mutant(tmp_path: Path, fault: str):
    expect_invariant(
        run_tlc(ROOT / "repo", tmp_path, "FeedbackOracle", fault),
        "ExactFeedback",
    )


@pytest.mark.parametrize("client", ["codex", "copilot", "agy"])
def test_feedback_budget(
    tmp_path: Path, git_worktree: Path, eng_assembly: Path, client: str
):
    root = git_worktree
    (root / "nested").mkdir()
    file = root / "VERBATIM"
    file.write_text("before")
    commit(root)
    cache = tmp_path / "cache"

    def invoke(**changes):
        return control(root / "nested", eng_assembly, cache, client, "test", **changes)

    assert invoke(start=True) == 0
    assert invoke() == 0
    file.write_text("after")
    assert invoke(active=True) == 0
    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(lambda _: invoke(), range(2))) == [0, 1]
    assert invoke(turn="2") == 0
    assert invoke(active=True) == 0
    assert control(root, eng_assembly, cache, client, "other") == 1
    assert not (root / "other").exists()
    assert all(
        b"DO NOT ECHO" not in p.read_bytes() for p in cache.rglob("*") if p.is_file()
    )


def test_foreign_event(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    (root / "file").touch()
    commit(root)
    valid = event(root, "codex", "x")
    cache = tmp_path / "cache"
    for msg in (
        b"{}{}",
        b'{"stop_hook_active":false,"stop_hook_active":true}',
        valid | {"cwd": str(tmp_path)},
        valid | {"hook_event_name": "SubagentStop"},
        valid | {"sessionId": "x", "stopReason": "end_turn"},
        valid | {"stop_hook_active": 0},
        valid | {"turn_id": ""},
        {k: v for k, v in valid.items() if k != "stop_hook_active"},
    ):
        answer = hook(root, eng_assembly, cache, msg)
        assert answer.returncode == 1 and json.loads(answer.stdout) == {}
        assert answer.stderr and b"DO NOT ECHO" not in answer.stderr
    assert not cache.exists()
    assert control(root, eng_assembly, cache, "agy", "y", fullyIdle=False) == 0
    assert (
        control(root, eng_assembly, cache, "agy", "y", rootConversationId="other") == 0
    )
    assert control(root, eng_assembly, cache, "agy", "y", executionNum=1) == 0


def test_foreign_anchor(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    (root / "file").write_text("old")
    commit(root)
    cache = tmp_path / "state"
    assert control(root, eng_assembly, cache, "copilot", "first", start=True) == 0
    (first,) = cache.glob("eng-feedback/*/origin.json")
    assert control(root, eng_assembly, cache, "copilot", "second", start=True) == 0
    (second,) = set(cache.glob("eng-feedback/*/origin.json")) - {first}
    second.write_bytes(first.read_bytes())
    assert control(root, eng_assembly, cache, "copilot", "second") == 1
    assert control(root, eng_assembly, cache, "copilot", "second") == 0
    assert control(root, eng_assembly, cache, "copilot", "first") == 0
    # Same payload under another worktree cannot inherit its anchor or budget.
    other = tmp_path / "another"
    git(root, "worktree", "add", "--detach", str(other), "HEAD")
    assert control(other, eng_assembly, cache, "copilot", "first") == 1


def test_changed_session(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    file = root / "file"
    file.write_text("old")
    commit(root)
    cache = tmp_path / "state"
    assert not control(root, eng_assembly, cache, "copilot", "scope", start=True)
    file.write_text("new")
    assert control(root, eng_assembly, cache, "copilot", "scope") == 1
    assert control(root, eng_assembly, cache, "copilot", "scope") == 0
    assert (
        control(root, eng_assembly, cache, "copilot", "scope", stopReason="cancelled")
        == 0
    )


def test_replacement_child_changes_feedback(
    tmp_path: Path, git_worktree: Path, eng_assembly: Path
):
    root = git_worktree
    path = root / "prior"
    path.write_text("original")
    commit(root)
    path.unlink()
    path.mkdir()
    child = path / "item.txt"
    child.write_text("first")
    git(root, "add", "-A")
    args = (root, eng_assembly, tmp_path / "state", "copilot", "replace")
    assert not control(*args, start=True)
    assert not control(*args)
    child.write_text("later")
    assert control(*args) == 1
    assert control(*args) == 0
    before = git(root, "status", "--porcelain")
    assert "AM prior/item.txt" in before
    child.write_text("again")
    assert git(root, "status", "--porcelain") == before
    assert control(*args, turn="2") == 1
    assert control(*args, turn="2") == 0


def test_mode_change(tmp_path: Path, git_worktree: Path, eng_assembly: Path):
    root = git_worktree
    git(root, "config", "core.filemode", "true")
    file = root / "changed"
    file.write_text("original")
    file.chmod(0o644)
    commit(root)
    file.write_text("modified")
    cache = tmp_path / "state"
    args = (root, eng_assembly, cache, "copilot", "mode")
    assert not control(*args, start=True)
    assert not control(*args)
    before = git(root, "status", "--porcelain")
    file.chmod(0o755)
    assert before == git(root, "status", "--porcelain")
    assert "mode change 100644 => 100755" in git(root, "diff", "--summary")
    assert control(*args) == 1
    assert control(*args) == 0


@pytest.mark.parametrize(
    ("client", "flags"),
    [
        ("codex", {"stopReason": "cancelled"}),
        ("codex", {"stop_reason": "cancelled"}),
        ("copilot", {"continuationActive": True}),
        ("copilot", {"terminationReason": "USER_CANCELED"}),
        ("agy", {"agentId": "child"}),
        ("agy", {"stop_hook_active": True}),
    ],
)
def test_mixed_signals(
    tmp_path: Path, git_worktree: Path, eng_assembly: Path, client: str, flags: dict
):
    root = git_worktree
    cache = tmp_path / "unused"
    result = hook(root, eng_assembly, cache, event(root, client, "mixed") | flags)
    assert result.returncode in (0, 1)
    assert "reason" not in json.loads(result.stdout)
    assert not cache.exists()


def test_reminder_reports_only_local_work(
    tmp_path: Path, git_worktree: Path, eng_assembly: Path
):
    root = git_worktree
    file = root / "file"
    file.write_text("before")
    commit(root)
    base = git(root, "rev-parse", "HEAD")
    cache = tmp_path / "state"
    assert not control(root, eng_assembly, cache, "copilot", "x", start=True)
    file.write_text("after")
    output = hook(root, eng_assembly, cache, event(root, "copilot", "x"))
    reason = json.loads(output.stdout)["reason"]
    assert f"agent status --base {base}" in reason
    assert "independent review" in reason
    assert (
        "No job" not in reason and "failures:" not in reason and "gaps:" not in reason
    )


@pytest.mark.parametrize("source", ["resume", "compact"])
def test_mixed_start_no_anchor(
    tmp_path: Path, git_worktree: Path, eng_assembly: Path, source: str
):
    root = git_worktree
    (root / "file").touch()
    commit(root)
    cache = tmp_path / "state"
    payload = event(root, "agy", "id", start=True) | {"source": source}
    result = hook(root, eng_assembly, cache, payload, start=True)
    assert result.returncode == 1 and json.loads(result.stdout) == {}
    assert not cache.exists()
    # Without a trusted initial observation the first ordinary stop
    # still has to warn, not treat the current tree as the original.
    assert control(root, eng_assembly, cache, "agy", "id") == 1
    assert control(root, eng_assembly, cache, "agy", "id") == 0
