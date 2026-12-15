import argparse
import subprocess
import sys
from pathlib import Path

from scripts import adr_index, commit_title, policy


def main() -> int:
    parser = argparse.ArgumentParser(description="Check repository conventions.")
    checks = parser.add_subparsers(dest="command", required=True)
    checks.add_parser("adr-index", help="Compare the ADR index to the records.")
    checks.add_parser("script-policy", help="Check repository script formats.")
    title = checks.add_parser("commit-title", help="Check APA title case.")
    title.add_argument("message_file", type=Path, help="Git commit message file")

    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        match args.command:
            case "adr-index":
                adr_index.check(root / "docs/02-architecture/adr")
            case "script-policy":
                policy.check(root)
            case "commit-title":
                commit_title.check(args.message_file.read_text(encoding="utf-8"))
            case _:
                parser.error("Unknown repository command")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"{args.command}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
