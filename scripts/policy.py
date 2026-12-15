"""Check the conventions for repository automation, leaving product code native."""

import ast
import os
import re
import subprocess
import sys
from pathlib import Path

SHELL = frozenset(".sh .bash .ksh .zsh .fish .ps1 .bat .cmd".split())
OTHER = frozenset(".js .jsx .ts .tsx .mjs .cjs .mts .cts .cs .csx .rb .pl".split())
ENTRY = Path("scripts/__main__.py")


def python_violation(path: Path, text: str) -> str | None:
    if re.search(r"^# /// script\s*$", text, re.MULTILINE):
        return "declare dependencies in the root pyproject.toml"
    try:
        module = ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        return f"invalid Python on line {exc.lineno}: {exc.msg}"
    if path != ENTRY:
        for node in module.body:
            if isinstance(node, ast.If) and any(
                isinstance(part, ast.Name) and part.id == "__name__"
                for part in ast.walk(node.test)
            ):
                return f"register commands in {ENTRY.as_posix()}"
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                return "move top-level calls into the command or a pytest test"
    if path.parts[0] == "scripts":
        for node in ast.walk(module):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                names = [node.module]
            else:
                continue
            for name in names:
                top = name.partition(".")[0]
                if top != "scripts" and top not in sys.stdlib_module_names:
                    return f"keep script imports on the standard library (found {name})"
    return None


def violation(path: Path, root: Path) -> str | None:
    parts = path.as_posix().lower().split("/")
    suffix = path.suffix.lower()
    file = root / path
    in_scripts = "scripts" in parts[:-1]
    at_root = len(parts) == 1
    automation = (
        in_scripts
        or "verification" in parts[:-1]
        or parts[0] in {"tools", "mise-tasks", ".mise"}
    )
    if suffix in SHELL:
        return "use the repository Python runner"
    if in_scripts and (parts[0] != "scripts" or suffix not in {".py", ".md"}):
        return "put automation modules in the root scripts package"
    if suffix in OTHER and (
        automation or (at_root and not path.stem.endswith(".config"))
    ):
        return "use the repository Python runner"
    if suffix == ".pkl" and path.parent.name.lower() == "verification":
        return "move executable checks into scripts"
    if not (automation or at_root) or file.is_symlink():
        return None
    if not suffix:
        with file.open("rb") as stream:
            if stream.read(2) == b"#!":
                return "standalone scripts are not allowed"
    if suffix == ".py":
        if at_root or not (in_scripts or "verification" in parts[:-1]):
            return "put commands in scripts and checks in pytest"
        text = file.read_text(encoding="utf-8-sig")
        if text.startswith("#!") or (path.name == "__main__.py" and path != ENTRY):
            return f"register commands in {ENTRY.as_posix()}"
        return python_violation(path, text)
    return None


def check(root: Path) -> None:
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
    )
    errors = []
    for raw in paths.split(b"\0"):
        if raw:
            path = Path(os.fsdecode(raw))
            if (root / path).is_file() and (reason := violation(path, root)):
                errors.append(f"{path}: {reason}")
    if errors:
        raise ValueError("\n".join(errors))
