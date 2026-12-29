"""ENG-018. Exercise the real CLI with a private, deterministic model socket."""

import json
import shutil
import socketserver
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
PROFILE = Path("repo/docs/07-operations/translation")
GUIDE = Path("repo/docs/01-governance/zh-Hans")
SOURCE = "repo/docs/04-contracts/demo.md"
TARGET = "repo/docs/04-contracts/zh-Hans/demo.md"
DIAGRAM = "```mermaid\ngraph LR\n A --> B\n```\n"
LITERAL = "```markdown\n[简体中文](keep.md)\n```\n"
DOC = (
    """# Example

## Process

See [the guide](../README.md#steps) for `eng` and ENG-018.

| Subject | Meaning |
| --- | --- |
| execution order | issued order |

"""
    + DIAGRAM
    + "\n"
    + LITERAL
)


def invoke(root, assembly, *args, data=None, success=True):
    result = subprocess.run(
        ["dotnet", assembly, "translate", *args],
        cwd=root,
        input=json.dumps(data) if data is not None else "",
        text=True,
        capture_output=True,
        timeout=40,
    )
    assert result.returncode == (0 if success else 1), (
        result.stderr,
        result.stdout[:600],
    )
    report = json.loads(result.stdout)
    assert (report["status"] == "ok") == success
    return report


@pytest.fixture
def docs(git_worktree):
    root = git_worktree
    shutil.copytree(ROOT / PROFILE, root / PROFILE)
    (root / TARGET).parent.mkdir(parents=True)
    (root / TARGET).write_text("published")
    (root / SOURCE).write_text(DOC)
    (root / "repo/docs/README.md").write_text("# Guide\n\n## Steps\n")
    return root


@pytest.fixture
def model():
    calls = []

    class Model(BaseHTTPRequestHandler):
        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append((self.path, request))
            content = request["messages"][0]["content"]
            if request["model"] == "hy-mt":
                reply = "草稿 " + content.split("\n\n")[-1]
            else:
                reply = content.split("草稿：")[-1].replace("草稿 ", "定稿 ")
            result = {"finish_reason": "stop", "message": {"content": reply}}
            body = json.dumps({"choices": [result]}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:
            pass

    # Avoid the short sockaddr_un path limit under long worktree roots.
    with tempfile.TemporaryDirectory(dir="/tmp") as temp:
        path = str(Path(temp) / "model.sock")
        with socketserver.ThreadingUnixStreamServer(path, Model) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield path, calls
            finally:
                server.shutdown()
                thread.join()


def test_local_translation(docs, eng_assembly, model, tmp_path):
    sock, calls = model
    draft = invoke(docs, eng_assembly, "draft", sock, SOURCE)
    assert {p for p, _ in calls} == {"/v1/chat/completions"}
    assert {r["model"] for _, r in calls} == {"hy-mt"}
    prompts = [r["messages"][0]["content"] for _, r in calls]
    assert any("execution order 翻译成 执行顺序" in s for s in prompts)
    assert any("issued order 翻译成 下发的执行指令" in s for s in prompts)
    assert not any("graph LR" in s for s in prompts)
    calls.clear()
    terms = docs / PROFILE / "terms.tsv"
    before = terms.read_text()
    terms.write_text(before.replace("执行顺序", "先后顺序"))
    stale = invoke(
        docs, eng_assembly, "review", sock, SOURCE, data=draft, success=False
    )
    assert "same inputs" in stale["diagnostics"][0]["message"]
    assert not calls
    terms.write_text(before)
    (docs / SOURCE).write_text(DOC.replace("graph LR", "graph TD"))
    invoke(docs, eng_assembly, "review", sock, SOURCE, data=draft, success=False)
    assert not calls
    (docs / SOURCE).write_text(DOC)

    reviewed = invoke(docs, eng_assembly, "review", sock, SOURCE, data=draft)
    assert {r["model"] for _, r in calls} == {"editor"}
    output = tmp_path / "translated"
    invoke(docs, eng_assembly, "render", output, SOURCE, data=reviewed)
    page = (output / TARGET).read_text()
    assert "# 定稿 Example\n" in page
    assert '<a name="process"></a>\n\n## 定稿 Process' in page
    assert "[原文](../demo.md)" in page
    assert "定稿 See [the guide](../../01-governance/zh-Hans/README.md#steps)" in page
    assert "| 定稿 execution order | 定稿 issued order |" in page
    assert DIAGRAM in page
    assert LITERAL in page
    assert (docs / SOURCE).read_text() == DOC
    assert (docs / TARGET).read_text() == "published"

    invoke(docs, eng_assembly, "render", output, SOURCE, data=reviewed, success=False)
    assert (output / TARGET).read_text() == page
    alias = tmp_path / "alias"
    alias.symlink_to(docs, target_is_directory=True)
    invoke(
        docs,
        eng_assembly,
        "render",
        alias / "out",
        SOURCE,
        data=reviewed,
        success=False,
    )
    assert not (docs / "out").exists()
    rejected = tmp_path / "invalid"
    batch = reviewed["translation"]["pages"][0]
    sample = next(u for u in batch["units"] if "ENG-018" in u["english"])
    complete = sample["text"]
    for piece in ("`eng`", "ENG-018", "](1)"):
        sample["text"] = complete.replace(piece, "")
        invoke(
            docs, eng_assembly, "render", rejected, SOURCE, data=reviewed, success=False
        )
        assert not rejected.exists()
    sample["text"] = complete
    batch["target"] = "repo/docs/00-human-input/changed.md"
    invoke(docs, eng_assembly, "render", rejected, SOURCE, data=reviewed, success=False)
    assert not rejected.exists()
    batch["target"] = TARGET
    batch["units"].pop()
    invoke(docs, eng_assembly, "render", rejected, SOURCE, data=reviewed, success=False)
    assert not rejected.exists()


def test_translation_inventory(eng_assembly):
    """Compare selection to Git, and run every input through Markdown reconstruction."""
    files = (
        subprocess.check_output(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT
        )
        .decode()
        .split("\0")
    )
    expected = {
        path
        for path in files
        if "/zh-Hans/" not in path
        and (
            path == "README.md"
            or (
                path.startswith(("repo/", "scopes/"))
                and path.endswith(".md")
                and any(
                    folder in path for folder in ("/docs/", "/tests/", "/verification/")
                )
            )
            or path.endswith("-workflow.json")
            and "/docs/00-human-input/" in path
        )
    }
    batch = invoke(ROOT, eng_assembly, "plan")
    pages = batch["translation"]["pages"]
    assert {p["source"] for p in pages} == expected
    assert len({p["target"] for p in pages}) == len(expected)
    for page in pages:
        assert "/zh-Hans/" in page["target"]
        for unit in page["units"]:
            unit["text"] = unit["english"]
    batch["translation"]["phase"] = "review"
    with tempfile.TemporaryDirectory() as directory:
        destination = Path(directory) / "rendered"
        invoke(ROOT, eng_assembly, "render", destination, data=batch)
        assert {str(p.relative_to(destination)) for p in destination.rglob("*.md")} == {
            p["target"] for p in pages
        }


def test_translation_context(docs, eng_assembly):
    cases = {
        "Node runs in a worker node.": [
            "Node 翻译成 Node",
            "worker node 翻译成 工作节点",
        ],
        "The supervisor rejects a closed order.": ["order 翻译成 执行指令"],
        "A paid order appears only once.": ["order 翻译成 订单"],
        "Both orders resolve to the same two components.": ["orders 翻译成 顺序"],
        "Test both completion orders.": ["orders 翻译成 顺序"],
        "Admission checks the issued orders.": ["issued orders 翻译成 下发的执行指令"],
        "Orders and Billing share a library.": ["Orders 翻译成 Orders"],
        "Check customer orders.": ["orders 翻译成 订单"],
        "Admission checks the orders.": ["orders 翻译成 执行指令"],
        "Trace the requirement.": ["Trace 翻译成 追溯"],
        "Replay the trace in TLC.": ["trace 翻译成 执行轨迹"],
        "Use a case-sensitive path.": ["case-sensitive path 翻译成 区分大小写的路径"],
        "Measure test coverage as a percentage.": ["test coverage 翻译成 测试覆盖率"],
        "List test coverage by component.": ["test coverage 翻译成 测试覆盖范围"],
    }
    (docs / SOURCE).write_text("# Cases\n\n" + "\n\n".join(cases) + "\n")
    report = invoke(docs, eng_assembly, "plan", SOURCE)
    units = report["translation"]["pages"][0]["units"]
    hints = {u["english"]: u["terms"] for u in units}
    for text, expected in cases.items():
        assert set(expected) <= set(hints[text])
    assert "case 翻译成 用例" not in hints["Use a case-sensitive path."]
    invoke(docs, eng_assembly, "plan", TARGET, success=False)


def test_published_glossary():
    entries = {}
    for line in (ROOT / PROFILE / "terms.tsv").read_text().splitlines()[1:]:
        kind, english, chinese = line.split("\t")
        key = english.casefold()
        assert key not in entries
        entries[key] = (kind, chinese)
    published = set()
    glossary = (ROOT / GUIDE / "glossary.md").read_text()
    for section in glossary.split("\n## ")[1:]:
        heading, _, table = section.partition("\n")
        for row in table.splitlines():
            if not row.startswith("| ") or row.startswith(
                ("| ---", "| 英文 ", "| 语境一 ")
            ):
                continue
            cells = row.strip("| ").split(" | ")
            pairs = [cells[:2]]
            if heading == "易混用法":
                pairs.append(cells[2:])
            for word, value in pairs:
                published.add(word.casefold())
                assert entries[word.casefold()][1] == value, word
    assert published
    assert {
        k for k, (kind, _) in entries.items() if kind in {"term", "modal", "status"}
    } <= published
