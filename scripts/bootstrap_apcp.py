#!/usr/bin/env python3
"""Create optional local Nexus-APCP starter state in a target repository.

This script is intentionally conservative:
- it never overwrites existing files;
- it creates only files explicitly requested by flags;
- it does not modify Git configuration or .gitignore;
- it does not run automatically when the skill activates.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS = SKILL_ROOT / "assets"


def copy_if_missing(src: Path, dst: Path) -> bool:
    if dst.exists():
        print(f"skip: {dst} already exists")
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    print(f"created: {dst}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap optional Nexus-APCP project state without overwriting files.")
    parser.add_argument("target", nargs="?", default=".", help="Target project directory")
    parser.add_argument("--context", action="store_true", help="Create PROJECT_CONTEXT.md")
    parser.add_argument("--tasks", action="store_true", help="Create TASK_PROGRESS.yaml")
    parser.add_argument("--profile", action="store_true", help="Create apcp-profile.json")
    parser.add_argument("--adr-dir", action="store_true", help="Create docs/ADR directory")
    args = parser.parse_args()

    if not any((args.context, args.tasks, args.profile, args.adr_dir)):
        parser.error("choose at least one of --context, --tasks, --profile, --adr-dir")

    target = Path(args.target).resolve()
    target.mkdir(parents=True, exist_ok=True)

    if args.context:
        copy_if_missing(ASSETS / "project-context.template.md", target / "PROJECT_CONTEXT.md")
    if args.tasks:
        copy_if_missing(ASSETS / "task-progress.template.yaml", target / "TASK_PROGRESS.yaml")
    if args.profile:
        copy_if_missing(ASSETS / "apcp-profile.example.json", target / "apcp-profile.json")
    if args.adr_dir:
        adr = target / "docs" / "ADR"
        adr.mkdir(parents=True, exist_ok=True)
        print(f"ensured: {adr}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
