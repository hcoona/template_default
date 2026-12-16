"""Exercise ENG-003 and ENG-004 with a disposable .NET tool and Git worktrees."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path("eng/src/Probe.csproj")
PROGRAM = PROJECT.with_name("Program.cs")
APP = "eng.exe" if os.name == "nt" else "eng"
QUERIES = (("context", "src/File with spaces.cs"), ("verify", "catalog"))


def write_rule(root: Path, rule: str) -> None:
    (root / PROGRAM).write_text(
        f"""using System.Text.Json;
Console.WriteLine(JsonSerializer.Serialize(new {{
    rule = "{rule}", cwd = Environment.CurrentDirectory, args
}}));
""",
        encoding="utf-8",
    )


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("NUGET_PACKAGES", str(tmp_path / "packages"))
    monkeypatch.setenv("DOTNET_NOLOGO", "1")
    root = tmp_path / "working copy"
    (root / PROJECT).parent.mkdir(parents=True)
    shutil.copyfile(ROOT / "global.json", root / "global.json")
    (root / "NuGet.Config").write_text(
        "<configuration><packageSources><clear /></packageSources></configuration>",
        encoding="utf-8",
    )
    (root / PROJECT).write_text(
        """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net11.0</TargetFramework>
    <Version>0.1.0</Version>
    <PackAsTool>true</PackAsTool>
    <ToolCommandName>eng</ToolCommandName>
    <PackageId>Example.DeliveryProbe</PackageId>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
""",
        encoding="utf-8",
    )
    write_rule(root, "A")
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Execution probe")
    git(root, "config", "user.email", "probe@example.invalid")
    git(root, "add", ".")
    git(root, "commit", "-qm", "test: Select A")
    return root


def observe(root: Path, *command: str) -> str:
    caller = root / "nested directory"
    caller.mkdir(exist_ok=True)
    rules = set()
    for query in QUERIES:
        output = subprocess.check_output([*command, *query], cwd=caller, text=True)
        result = json.loads(output)
        assert Path(result["cwd"]).samefile(caller)
        assert result["args"] == list(query)
        rules.add(result["rule"])
    assert len(rules) == 1
    return rules.pop()


def build(root: Path, directory: Path) -> Path:
    output = directory / "app"
    subprocess.run(
        [
            "dotnet",
            "build",
            str(PROJECT),
            "-c",
            "Release",
            "--artifacts-path",
            directory,
            "--output",
            output,
        ],
        cwd=root,
        check=True,
    )
    assembly = output / "Probe.dll"
    assert assembly.is_file()
    return assembly


def run_checkout(root: Path) -> str:
    before = git(root, "status", "--porcelain")
    with tempfile.TemporaryDirectory(dir=root.parent) as fresh:
        assembly = build(root, Path(fresh))
        result = observe(root, "dotnet", str(assembly))
    assert git(root, "status", "--porcelain") == before
    return result


def install(root: Path, directory: Path) -> Path:
    feed = directory / "feed"
    tools = directory / "tools"
    subprocess.run(
        [
            "dotnet",
            "pack",
            str(PROJECT),
            "-c",
            "Release",
            "--artifacts-path",
            directory / "artifacts",
            "--output",
            feed,
        ],
        cwd=root,
        check=True,
    )
    subprocess.run(
        [
            "dotnet",
            "tool",
            "install",
            "Example.DeliveryProbe",
            "--source",
            feed,
            "--version",
            "0.1.0",
            "--tool-path",
            tools,
        ],
        cwd=root,
        check=True,
    )
    return tools / APP


def test_checkout_with_an_older_installation(
    workspace: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    installed = install(workspace, tmp_path / "first")
    monkeypatch.setenv("PATH", str(installed.parent), prepend=os.pathsep)
    assert observe(workspace, "eng") == "A"
    assert run_checkout(workspace) == "A"
    assert not git(workspace, "status", "--porcelain")

    source = workspace / PROGRAM
    before = source.stat()
    write_rule(workspace, "B")
    os.utime(source, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert source.stat().st_size == before.st_size
    assert source.stat().st_mtime_ns == before.st_mtime_ns
    assert run_checkout(workspace) == "B"
    assert observe(workspace, "eng") == "A"

    second = install(workspace, tmp_path / "second")
    assert observe(workspace, str(second)) == "B"
    assert observe(workspace, str(installed)) == "A"

    source.write_text("#error intentional failure\n", encoding="utf-8")
    with pytest.raises(subprocess.CalledProcessError) as failure:
        run_checkout(workspace)
    assert failure.value.cmd[1] == "build"


def test_revision_and_worktree_selection(workspace: Path, tmp_path: Path) -> None:
    git(workspace, "switch", "-qc", "candidate")
    write_rule(workspace, "B")
    git(workspace, "commit", "-qam", "test: Select B")
    revision = git(workspace, "rev-parse", "HEAD")
    assert run_checkout(workspace) == "B"
    git(workspace, "switch", "-q", "main")
    assert run_checkout(workspace) == "A"

    review = tmp_path / "review"
    git(workspace, "worktree", "add", "-q", "--detach", str(review), revision)
    assert run_checkout(review) == "B"
    git(workspace, "switch", "-q", "candidate")
    assert git(workspace, "rev-parse", "HEAD") == git(review, "rev-parse", "HEAD")
    write_rule(workspace, "C")
    write_rule(review, "D")
    assert run_checkout(workspace) == "C"
    assert run_checkout(review) == "D"
    assert run_checkout(workspace) == "C"
