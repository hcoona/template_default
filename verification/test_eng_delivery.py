"""Exercise ENG-003 and ENG-004 with a disposable .NET tool and Git worktrees."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "verification/fixtures"
PROJECT = Path("eng/src/Probe.csproj")
PROGRAM = PROJECT.with_name("Program.cs")
APP = "eng.exe" if os.name == "nt" else "eng"
QUERIES = (("context", "src/File with spaces.cs"), ("verify", "catalog"))


def write_rule(root: Path, rule: str) -> None:
    (root / PROGRAM).write_text(
        f"""using System.Reflection;
using System.Text.Json;
Console.WriteLine(JsonSerializer.Serialize(new {{
    rule = "{rule}", assembly = Assembly.GetExecutingAssembly().Location,
    cwd = Environment.CurrentDirectory, args
}}));
""",
        encoding="utf-8",
    )


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


@pytest.fixture
def workspace(
    git_worktree: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    monkeypatch.setenv("NUGET_PACKAGES", str(tmp_path / "packages"))
    monkeypatch.setenv("DOTNET_NOLOGO", "1")
    root = git_worktree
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
    git(root, "config", "user.name", "Execution probe")
    git(root, "config", "user.email", "probe@example.invalid")
    git(root, "add", ".")
    git(root, "commit", "-qm", "test: Select A")
    return root


def observe(
    root: Path,
    *command: str,
    components: set[str] | None = None,
    packaged: bytes | None = None,
) -> str:
    caller = root / "nested directory"
    caller.mkdir(exist_ok=True)
    markers = set()
    for query in QUERIES:
        output = subprocess.check_output([*command, *query], cwd=caller, text=True)
        result = json.loads(output)
        assert Path(result["cwd"]).samefile(caller)
        assert result["args"] == list(query)
        if packaged is not None:
            assert Path(result["assembly"]).read_bytes() == packaged
        if components is None:
            markers.add(result["rule"])
        else:
            assert set(result["components"]) == components
            markers.add(result["module"])
    assert len(markers) == 1
    return markers.pop()


def build(root: Path, directory: Path) -> Path:
    before = git(root, "status", "--porcelain")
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
    assert git(root, "status", "--porcelain") == before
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


def packaged_assembly(directory: Path) -> bytes:
    (package,) = (directory / "feed").glob("*.nupkg")
    with ZipFile(package) as archive:
        (assembly,) = (
            name
            for name in archive.namelist()
            if name.startswith("tools/") and name.endswith("/Probe.dll")
        )
        return archive.read(assembly)


def test_installed_reader_across_commits(
    workspace: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shutil.copyfile(FIXTURES / "ReadCatalog.cs.in", workspace / PROGRAM)
    export = Path("verification/catalog")
    (workspace / export).mkdir(parents=True)
    for name in ("Catalog.pkl", "Export.pkl"):
        shutil.copyfile(ROOT / export / name, workspace / export / name)
    catalog = workspace / "repoCatalog.pkl"
    original = (
        'amends "verification/catalog/Catalog.pkl"\n'
        'components { ["eng"] { primaryProject = "src/Probe.csproj" } }\n'
    )
    catalog.write_text(original, encoding="utf-8")
    git(workspace, "add", ".")
    git(workspace, "commit", "-qm", "test: Read the Catalog")
    installed = install(workspace, tmp_path / "reader")
    pkl = shutil.which("pkl")
    assert pkl is not None

    def read(root: Path, *components: str) -> str:
        # Give the installed tool Pkl but no SDK command on the search path.
        with monkeypatch.context() as env:
            env.setenv("PROBE_PKL", str(Path(pkl).resolve()))
            env.setenv("PATH", str(installed.parent))
            assert shutil.which("dotnet") is None
            return observe(root, str(installed), components=set(components))

    module = read(workspace, "eng")
    git(workspace, "switch", "-qc", "orders")
    orders = workspace / "Orders"
    orders.mkdir()
    shutil.copyfile(FIXTURES / "Project.csproj.in", orders / "Orders.csproj")
    git(workspace, "add", "Orders")
    git(workspace, "commit", "-qm", "test: Add Orders")
    assert read(workspace, "eng") == module

    registered = original.replace(
        '["eng"]', '["Orders"] { primaryProject = "Orders.csproj" }\n    ["eng"]'
    )
    catalog.write_text(registered, encoding="utf-8")
    git(workspace, "commit", "-qam", "test: Register Orders")
    assert read(workspace, "eng", "Orders") == module
    git(workspace, "switch", "-q", "main")
    assert read(workspace, "eng") == module
    git(workspace, "switch", "-q", "orders")
    assert read(workspace, "eng", "Orders") == module

    review = tmp_path / "review"
    git(workspace, "worktree", "add", "-q", "--detach", str(review), "HEAD")
    (review / "repoCatalog.pkl").write_text(original, encoding="utf-8")
    assert read(review, "eng") == module
    assert read(workspace, "eng", "Orders") == module
    (review / "repoCatalog.pkl").write_text("invalid syntax", encoding="utf-8")
    with pytest.raises(subprocess.CalledProcessError):
        read(review, "eng")
    assert read(workspace, "eng", "Orders") == module
    (review / "repoCatalog.pkl").write_text(registered, encoding="utf-8")
    assert read(review, "eng", "Orders") == module


def test_checkout_with_an_older_installation(
    workspace: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    installed = install(workspace, tmp_path / "first")
    original = packaged_assembly(tmp_path / "first")
    monkeypatch.setenv("PATH", str(installed.parent), prepend=os.pathsep)
    assert observe(workspace, "eng", packaged=original) == "A"
    assert run_checkout(workspace) == "A"
    assert not git(workspace, "status", "--porcelain")

    source = workspace / PROGRAM
    before = source.stat()
    write_rule(workspace, "B")
    os.utime(source, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert source.stat().st_size == before.st_size
    assert source.stat().st_mtime_ns == before.st_mtime_ns
    assert run_checkout(workspace) == "B"
    assert observe(workspace, "eng", packaged=original) == "A"

    second = install(workspace, tmp_path / "second")
    rebuilt = packaged_assembly(tmp_path / "second")
    assert rebuilt != original
    assert observe(workspace, str(second), packaged=rebuilt) == "B"
    assert observe(workspace, str(installed), packaged=original) == "A"

    source.write_text("#error intentional failure\n", encoding="utf-8")
    with pytest.raises(subprocess.CalledProcessError) as failure:
        run_checkout(workspace)
    assert failure.value.cmd[1] == "build"


def test_revision_and_worktree_selection(workspace: Path, tmp_path: Path) -> None:
    git(workspace, "switch", "-qc", "candidate")
    write_rule(workspace, "B")
    git(workspace, "commit", "-qam", "test: Select B")
    revision = git(workspace, "rev-parse", "HEAD")
    candidate = build(workspace, tmp_path / "candidate")
    assert observe(workspace, "dotnet", str(candidate)) == "B"
    git(workspace, "switch", "-q", "main")
    assert run_checkout(workspace) == "A"

    review = tmp_path / "review"
    git(workspace, "worktree", "add", "-q", "--detach", str(review), revision)
    assert observe(review, "dotnet", str(candidate)) == "B"
    git(workspace, "switch", "-q", "candidate")
    assert git(workspace, "rev-parse", "HEAD") == git(review, "rev-parse", "HEAD")
    write_rule(workspace, "C")
    write_rule(review, "D")
    edited = build(workspace, tmp_path / "edited")
    assert observe(workspace, "dotnet", str(edited)) == "C"
    assert run_checkout(review) == "D"
    assert observe(workspace, "dotnet", str(edited)) == "C"
