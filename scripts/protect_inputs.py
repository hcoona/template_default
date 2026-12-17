"""Best-effort checks for writes exposed by local agent tools (INPUT-001)."""

import io
import json
import os
import re
import shlex
from collections.abc import Iterator
from pathlib import Path
from typing import Any

PATCH_PATH = re.compile(
    r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.MULTILINE
)
EDITORS = {"edit", "create", "str_replace_editor", "edit_file", "write_file"}
SHELLS = {"Bash", "bash", "run_command"}
READ_ONLY = (
    "Original inputs are read-only for agents. Propose edits in a derived document. "
    "For an intact relocation use git mv and follow INPUT-005."
)


def protected(root: Path, path: Path) -> bool:
    # Keep the spelled path too, in case a link points out of the collection.
    for candidate in (
        Path(os.path.abspath(path)),
        Path(os.path.realpath(path, strict=os.path.ALLOW_MISSING)),
    ):
        if candidate.is_relative_to(root):
            parts = candidate.relative_to(root).parts
            if any(
                a.casefold() == "docs" and b.casefold() == "00-human-input"
                for a, b in zip(parts, parts[1:], strict=False)
            ):
                return True
    return False


def originals_below(root: Path, path: Path) -> Iterator[Path]:
    # Only inspect trees on removal or relocation, including untracked inputs.
    if path.is_dir() and not path.is_symlink() and path.resolve().is_relative_to(root):
        for folder in path.rglob("00-human-input", case_sensitive=False):
            if folder.parent.name.casefold() == "docs":
                yield folder


def unsafe_rename(root: Path, source: Path, target: Path) -> bool:
    if target.is_dir():
        target /= source.name
    source_protected = protected(root, source)
    target_protected = protected(root, target)
    if source_protected or target_protected:
        return source_protected != target_protected or os.path.lexists(target)
    return any(
        os.path.lexists(target)
        or not protected(root, target / folder.relative_to(source))
        for folder in originals_below(root, source)
    )


def copy_destination(args: list[str]) -> str:
    options = iter(args)
    for arg in options:
        if arg == "--":
            break
        if arg == "--target-directory":
            return required(next(options, None))
        if arg.startswith("--target-directory="):
            return required(arg.partition("=")[2])
        # Short flags without values can precede -t, as in cp -at or install -Dt.
        if target := re.fullmatch(r"-[abCcDdFfHiLlNnPpRrsTuvx]*t(.*)", arg):
            return required(target[1] or next(options, None))
    return required(args[-1] if args else None)


def sed_targets(args: list[str]) -> list[str]:
    """An expression or a script file can replace the first positional script."""
    options = iter(args)
    positional = []
    explicit_script = False
    for arg in options:
        if arg == "--":
            positional.extend(options)
            break
        if arg in {"-e", "--expression", "-f", "--file"}:
            required(next(options, None))
            explicit_script = True
        elif arg.startswith(("-e", "-f", "--expression=", "--file=")):
            explicit_script = True
        elif not arg.startswith("-"):
            positional.append(arg)
    return positional if explicit_script else positional[1:]


def writes_input(root: Path, cwd: Path, words: list[str]) -> bool:
    if not words:
        return False
    git_move = words[:2] == ["git", "mv"]
    if git_move or words[:2] == ["git", "rm"]:
        words = words[1:]
    tool = Path(words[0]).name
    args = words[1:]
    if tool in {"cp", "install"}:
        return protected(root, cwd / copy_destination(args))
    if tool == "sed" and any(w.startswith(("-i", "--in-place")) for w in args):
        return any(protected(root, cwd / target) for target in sed_targets(args))
    paths = [cwd / w for w in args if w and not w.startswith("-")]
    if git_move and len(paths) == 2:
        return unsafe_rename(root, *paths)
    if tool in {"rm", "mv"}:
        return any(
            protected(root, path) or any(originals_below(root, path)) for path in paths
        )
    if tool not in {"tee", "unlink", "touch", "rmdir"}:
        return False
    return any(protected(root, path) for path in paths)


class ShellInput(io.StringIO):
    def readline(self, size: int = -1, /) -> str:
        # shlex skips a comment with readline(). Keep the newline for its
        # character reader so the next command starts with fresh operands.
        line = super().readline(size)
        if line.endswith("\n"):
            self.seek(self.tell() - 1)
        return line


def shell_violation(root: Path, cwd: Path, command: str) -> bool:
    """Recognize literal operands only. Never evaluate or run a command."""
    lexer = shlex.shlex(ShellInput(command), posix=True, punctuation_chars=";&|<>\n")
    lexer.whitespace_split = True
    lexer.whitespace = " \t\r"
    words: list[str] = []
    for word in lexer:
        if word in {"<", "<<", "<<<", ">", ">>", ">|", "&>", "&>>", "<>"}:
            target = required(next(lexer, None))
            if all(c in lexer.punctuation_chars for c in target):
                # shlex drops quotes. In grep '<' > file the first token
                # is a literal argument. Keep the following operator visible.
                words.append(word)
                lexer.push_token(target)
            elif word not in {"<", "<<", "<<<"} and protected(root, cwd / target):
                return True
        elif word and all(c in ";&|\n" for c in word):
            if writes_input(root, cwd, words):
                return True
            if len(words) == 2 and words[0] == "cd":
                cwd /= words[1]
            words = []
        else:
            words.append(word)
    return writes_input(root, cwd, words)


def required(value: object) -> str:
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise ValueError("Missing tool argument")
    return value


def violation(root: Path, cwd: Path, name: str, args: dict[str, Any]) -> bool:
    if name == "apply_patch":
        paths = PATCH_PATH.findall(
            required(args.get("command") or args.get("input") or args.get("patch"))
        )
        return not paths or any(protected(root, cwd / path.strip()) for path in paths)
    if name == "str_replace_editor" and args.get("command") == "view":
        return False
    if name in EDITORS:
        return protected(root, cwd / required(args.get("path") or args.get("Path")))
    command = required(args.get("command") or args.get("CommandLine"))
    return shell_violation(root, cwd, command)


def check(root: Path, event: dict[str, Any]) -> dict[str, Any] | None:
    """Return the host's denial format. Leave other permission checks in force."""
    if "toolCall" in event:
        name, args = event["toolCall"].get("name"), event["toolCall"].get("args")
    elif "toolName" in event:
        name, args = event["toolName"], event.get("toolArgs")
    else:
        name, args = event.get("tool_name"), event.get("tool_input")

    blocked = False
    reason = READ_ONLY
    if name == "apply_patch" or name in EDITORS or name in SHELLS:
        try:
            if isinstance(args, str):
                args = json.loads(args)
            cwd = Path(required(event.get("cwd")))
            if not cwd.is_absolute() or not isinstance(args, dict):
                raise ValueError("Missing tool arguments or working directory")
            blocked = violation(root, cwd, name, args)
        except OSError, ValueError:
            blocked = True
            reason = (
                "Cannot determine write targets. Use a direct tool with explicit paths."
            )

    if "toolCall" in event:
        return (
            {"decision": "deny", "reason": reason} if blocked else {"decision": "allow"}
        )
    if not blocked:
        return None
    denial = {"permissionDecision": "deny", "permissionDecisionReason": reason}
    if "toolName" in event:
        return denial
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", **denial}}
