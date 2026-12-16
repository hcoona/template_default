"""Best-effort checks for writes exposed by local agent tools (INPUT-001)."""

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


def writes_input(root: Path, cwd: Path, words: list[str]) -> bool:
    if not words:
        return False
    git_move = words[:2] == ["git", "mv"]
    if git_move or words[:2] == ["git", "rm"]:
        words = words[1:]
    tool = Path(words[0]).name
    paths = [cwd / w for w in words[1:] if w and not w.startswith("-")]
    if git_move and len(paths) == 2:
        return unsafe_rename(root, *paths)
    if tool in {"rm", "mv"}:
        return any(
            protected(root, path) or any(originals_below(root, path)) for path in paths
        )
    if tool == "sed" and any(w.startswith(("-i", "--in-place")) for w in words[1:]):
        paths = paths[1:]
    elif tool in {"cp", "install"}:
        paths = paths[-1:]
    elif tool not in {"tee", "unlink", "touch", "rmdir"}:
        return False
    return any(protected(root, path) for path in paths)


def shell_violation(root: Path, cwd: Path, command: str) -> bool:
    """Recognize literal operands only. Never evaluate or run a command."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|>\n")
    lexer.whitespace = " \t\r"
    words: list[str] = []
    for word in lexer:
        if word in {">", ">>", ">|", "&>", "&>>"}:
            if protected(root, cwd / required(next(lexer, None))):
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
