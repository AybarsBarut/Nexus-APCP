#!/usr/bin/env python3
"""Lightweight stdlib-only validation for the Nexus-APCP Agent Skill bundle."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

REQUIRED_REFERENCES = [
    "core-execution.md",
    "context-state.md",
    "engineering-workflows.md",
    "orchestration.md",
    "security-audit.md",
    "security-reverse-routing.md",
    "design-systems.md",
    "prose-seo-localization.md",
    "gamedev-unity.md",
    "repository-refactor.md",
    "product-protocols.md",
    "templates.md",
    "source-map.md",
]

EMOJI_RE = re.compile(
    "["
    "\U0001F000-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0000FE0E-\U0000FE0F"
    "\U0000200D"
    "\U000020E3"
    "]"
)

PERSONAL_ATTRIBUTION_RE = re.compile(
    r"\b(?:\x61ybars|\x61ybars\x62arut|\x62arut|\x34\x72chura|\x61rchura)\b",
    re.IGNORECASE,
)

CANONICAL_REPO_URL_RE = re.compile(
    r"https://(?:raw\.githubusercontent\.com|github\.com)/\x61ybars\x62arut/Nexus-APCP(?:/[^\s)\"'>`#]*)?(?:#[^\s)\"'>`]*)?",
    re.IGNORECASE,
)


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def parse_frontmatter(text: str) -> dict[str, str]:
    normalized = text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter")
    end = normalized.find("\n---\n", 4)
    if end < 0:
        fail("SKILL.md frontmatter closing delimiter not found")
    block = normalized[4:end]
    values: dict[str, str] = {}
    for line in block.splitlines():
        if not line or line.startswith(" ") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"')
    return values


def main() -> int:
    if not SKILL.exists():
        fail("SKILL.md missing")
    text = SKILL.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)

    name = fm.get("name", "")
    desc = fm.get("description", "")
    lic = fm.get("license", "")
    if not name or not NAME_RE.fullmatch(name):
        fail("name must be lowercase kebab-case")
    if name != ROOT.name.lower():
        fail(f"name '{name}' must match parent directory '{ROOT.name.lower()}'")
    if len(name) > 64:
        fail("name exceeds 64 characters")
    if lic != "MIT":
        fail("license must be MIT")
    if not desc or len(desc) > 1024:
        fail("description must be 1..1024 characters")
    if len(text.splitlines()) > 500:
        fail("SKILL.md exceeds 500 lines")

    required_files = [
        ROOT / "ATTRIBUTIONS.md",
        *[ROOT / "references" / ref for ref in REQUIRED_REFERENCES],
    ]
    missing = [str(p.relative_to(ROOT)) for p in required_files if not p.exists()]
    if missing:
        fail("missing required bundle files: " + ", ".join(missing))

    for check_path in [SKILL, *required_files]:
        content = check_path.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(content.splitlines(), start=1):
            if EMOJI_RE.search(line):
                fail(f"emoji found in {check_path.relative_to(ROOT)}:{idx}")
            sanitized = CANONICAL_REPO_URL_RE.sub("", line)
            if PERSONAL_ATTRIBUTION_RE.search(sanitized):
                fail(f"personal attribution found in {check_path.relative_to(ROOT)}:{idx}")

    print("OK: Nexus-APCP skill structure is valid")
    print(f"name={name}")
    print(f"SKILL.md lines={len(text.splitlines())}")
    print(f"description chars={len(desc)}")
    print(f"references={len(REQUIRED_REFERENCES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
