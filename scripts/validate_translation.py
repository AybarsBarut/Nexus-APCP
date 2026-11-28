#!/usr/bin/env python3
"""Validate structural and protected-token integrity of localized resource files.

Supported formats:
  - JSON / ARB
  - YAML (requires PyYAML)
  - gettext PO / POT
  - XML / RESX / Android resource XML
  - Apple .strings
  - CSV / TSV

The tool deliberately reports some "review" findings (for example prose left
identical to the source). Those are not always errors; a localizer should
resolve expected cases before presenting results to the user.

Usage:
    python3 validate_translation.py SOURCE TARGET
    python3 validate_translation.py source.csv target.csv --columns title,description
    python3 validate_translation.py source.json target.json --strict-newlines
    python3 validate_translation.py source.po target.po --json-report report.json
"""
from __future__ import annotations

import argparse
import ast
import csv
import html
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Iterable
import xml.etree.ElementTree as ET


# ----------------------------- reporting ----------------------------------

@dataclass
class Issue:
    severity: str  # error | warning
    code: str
    path: str
    message: str


def add(issues: list[Issue], severity: str, code: str, path: str, message: str) -> None:
    issues.append(Issue(severity, code, path or "<root>", message))


# --------------------------- token integrity -------------------------------

# Patterns intentionally favor false-positive review warnings over silently
# accepting runtime-token corruption.
TOKEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("handlebars", re.compile(r"\{\{[^{}]+\}\}")),
    ("js_template", re.compile(r"\$\{[^{}]+\}")),
    ("python_named_printf", re.compile(r"%\([A-Za-z_][A-Za-z0-9_.-]*\)[#0 +\-']*(?:\d+|\*)?(?:\.\d+|\.\*)?[hlL]?[diouxXeEfFgGcrsa%]")),
    # Covers common C/Android/Apple printf forms: %s, %1$s, %@, %2$@, %.2f, %02d, %ld, %lld.
    ("printf", re.compile(r"%(?:(?:\d+)\$)?[-+#0 ']*(?:\d+|\*)?(?:\.\d+|\.\*)?(?:hh|h|ll|l|L|z|j|t)?[diuoxXfFeEgGaAcspn@%]")),
    ("windows_env", re.compile(r"%[A-Za-z_][A-Za-z0-9_]*%")),
    ("html_tag", re.compile(r"</?[A-Za-z][^<>]*?>")),
    ("entity", re.compile(r"&(?:[A-Za-z][A-Za-z0-9]+|#\d+|#x[0-9A-Fa-f]+);")),
    ("url", re.compile(r"(?:https?|ftp)://[^\s<>'\"\])}]+")),
    ("email", re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![\w.-])")),
    ("android_ref", re.compile(r"(?:@|\?)[A-Za-z_][\w.-]*/[A-Za-z0-9_.-]+")),
    ("markdown_inline_code", re.compile(r"(?<!`)`[^`\n]+`(?!`)")),
]

SIMPLE_BRACE_RE = re.compile(r"\{[A-Za-z_0-9][^{}]*\}")
PROSE_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿĀ-žĞİıŞşÇçÖöÜü]{3,}")


def top_level_brace_groups(text: str) -> list[str]:
    """Return balanced top-level {...} groups, ignoring doubled {{...}} starts."""
    groups: list[str] = []
    depth = 0
    start = None
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "{" and not (i + 1 < len(text) and text[i + 1] == "{"):
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0 and start is not None:
                groups.append(text[start : i + 1])
                start = None
        i += 1
    return groups


def icu_signature(text: str) -> Counter[str]:
    sig: Counter[str] = Counter()
    for group in top_level_brace_groups(text):
        inner = group[1:-1]
        m = re.match(r"\s*([A-Za-z_][\w.-]*)\s*,\s*(plural|selectordinal|select)\s*,", inner)
        if not m:
            continue
        var, kind = m.group(1), m.group(2)
        rest = inner[m.end():]
        selectors = re.findall(r"(?:^|[}\s])((?:=?-?\d+)|zero|one|two|few|many|other|[A-Za-z_][\w.-]*)\s*\{", rest)
        sig[f"{var}|{kind}|{','.join(selectors)}"] += 1
    return sig


def fenced_code_blocks(text: str) -> Counter[str]:
    return Counter(re.findall(r"```.*?```|~~~.*?~~~", text, flags=re.S))


def protected_tokens(text: str) -> dict[str, Counter[str]]:
    result: dict[str, Counter[str]] = {}

    for name, pattern in TOKEN_PATTERNS:
        matches = Counter(pattern.findall(text))
        if matches:
            result[name] = matches

    # Single-brace placeholders are checked separately from ICU groups. Mask
    # ICU blocks first so branch bodies do not get mistaken for normal format placeholders.
    masked = text
    for group in top_level_brace_groups(text):
        if re.match(r"\{\s*[A-Za-z_][\w.-]*\s*,\s*(?:plural|selectordinal|select)\s*,", group):
            masked = masked.replace(group, " " * len(group), 1)
    braces = Counter(SIMPLE_BRACE_RE.findall(masked))
    if braces:
        result["brace_placeholder"] = braces

    icu = icu_signature(text)
    if icu:
        result["icu_structure"] = icu

    code = fenced_code_blocks(text)
    if code:
        result["markdown_fenced_code"] = code

    return result


def leading_ws(s: str) -> str:
    return re.match(r"^\s*", s).group(0)  # type: ignore[union-attr]


def trailing_ws(s: str) -> str:
    return re.search(r"\s*$", s).group(0)  # type: ignore[union-attr]


def check_string(
    source: str,
    translated: Any,
    path: str,
    issues: list[Issue],
    *,
    strict_newlines: bool,
    warn_identical: bool = True,
) -> None:
    if not isinstance(translated, str):
        add(issues, "error", "TYPE_CHANGED", path, f"expected string, got {type(translated).__name__}")
        return

    src_tokens = protected_tokens(source)
    tr_tokens = protected_tokens(translated)
    for kind in sorted(set(src_tokens) | set(tr_tokens)):
        src = src_tokens.get(kind, Counter())
        dst = tr_tokens.get(kind, Counter())
        if src != dst:
            missing = list((src - dst).elements())
            added = list((dst - src).elements())
            detail = []
            if missing:
                detail.append(f"missing {missing!r}")
            if added:
                detail.append(f"added/changed {added!r}")
            add(issues, "error", "TOKEN_MISMATCH", path, f"{kind} mismatch: " + "; ".join(detail))

    if source.strip() and not translated.strip():
        add(issues, "error", "EMPTY_TRANSLATION", path, "translation is empty but source is not")

    # Leading/trailing whitespace is often structural in concatenated resources.
    if source and translated and leading_ws(source) != leading_ws(translated):
        add(issues, "warning", "LEADING_WHITESPACE", path, "leading whitespace changed")
    if source and translated and trailing_ws(source) != trailing_ws(translated):
        add(issues, "warning", "TRAILING_WHITESPACE", path, "trailing whitespace changed")

    if strict_newlines and source.count("\n") != translated.count("\n"):
        add(
            issues,
            "error",
            "NEWLINE_COUNT",
            path,
            f"newline count changed ({source.count(chr(10))} -> {translated.count(chr(10))})",
        )

    looks_like_prose = bool(PROSE_RE.search(source))
    pure_runtime = bool(source.strip()) and any(
        pat.fullmatch(source.strip()) for _, pat in TOKEN_PATTERNS
    )
    if warn_identical and source == translated and looks_like_prose and not pure_runtime:
        add(
            issues,
            "warning",
            "IDENTICAL_PROSE",
            path,
            "translation is identical to source; confirm it is intentionally preserved",
        )


# --------------------------- JSON / YAML -----------------------------------

def load_json_or_yaml(path: Path, fmt: str) -> Any:
    text = path.read_text(encoding="utf-8-sig")
    if fmt == "json":
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise RuntimeError("PyYAML is required to validate YAML files (pip install pyyaml)") from exc
    return yaml.safe_load(text)


def walk_structured(
    source: Any,
    translated: Any,
    path: str,
    issues: list[Issue],
    *,
    strict_newlines: bool,
) -> None:
    if isinstance(source, dict):
        if not isinstance(translated, dict):
            add(issues, "error", "TYPE_CHANGED", path, f"expected object, got {type(translated).__name__}")
            return
        src_keys, tr_keys = list(source.keys()), list(translated.keys())
        if src_keys != tr_keys:
            # Distinguish order-only from actual key differences.
            if set(src_keys) == set(tr_keys):
                add(issues, "warning", "KEY_ORDER", path, "object key order changed")
            else:
                for key in src_keys:
                    if key not in translated:
                        add(issues, "error", "MISSING_KEY", f"{path}.{key}" if path else str(key), "missing from translated file")
                for key in tr_keys:
                    if key not in source:
                        add(issues, "error", "EXTRA_KEY", f"{path}.{key}" if path else str(key), "present only in translated file")
        for key in src_keys:
            if key in translated:
                child = f"{path}.{key}" if path else str(key)
                walk_structured(source[key], translated[key], child, issues, strict_newlines=strict_newlines)
        return

    if isinstance(source, list):
        if not isinstance(translated, list):
            add(issues, "error", "TYPE_CHANGED", path, f"expected array, got {type(translated).__name__}")
            return
        if len(source) != len(translated):
            add(issues, "error", "ARRAY_LENGTH", path, f"array length changed ({len(source)} -> {len(translated)})")
        for i, (s_item, t_item) in enumerate(zip(source, translated)):
            walk_structured(s_item, t_item, f"{path}[{i}]", issues, strict_newlines=strict_newlines)
        return

    if isinstance(source, str):
        check_string(source, translated, path, issues, strict_newlines=strict_newlines)
        return

    # bool is a subclass of int, so equality with 1/0 can be misleading; type must match.
    if type(source) is not type(translated) or source != translated:
        add(
            issues,
            "error",
            "NONSTRING_CHANGED",
            path,
            f"non-string value changed ({source!r} -> {translated!r})",
        )


# ------------------------------- PO ----------------------------------------

def po_unquote(token: str) -> str:
    token = token.strip()
    try:
        value = ast.literal_eval(token)
    except Exception as exc:
        raise ValueError(f"invalid PO quoted string: {token}") from exc
    if not isinstance(value, str):
        raise ValueError(f"invalid PO string literal: {token}")
    return value


def parse_po(path: Path) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    current: dict[str, Any] = {"msgstr_plural": {}}
    active: tuple[str, int | None] | None = None

    def flush() -> None:
        nonlocal current, active
        if any(k in current for k in ("msgid", "msgctxt", "msgid_plural")) or current["msgstr_plural"]:
            entries.append(current)
        current = {"msgstr_plural": {}}
        active = None

    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("#"):
            continue

        m = re.match(r"(msgctxt|msgid_plural|msgid|msgstr)\s+(\".*\")$", line)
        if m:
            field = m.group(1)
            current[field] = po_unquote(m.group(2))
            active = (field, None)
            continue

        m = re.match(r"msgstr\[(\d+)\]\s+(\".*\")$", line)
        if m:
            idx = int(m.group(1))
            current["msgstr_plural"][idx] = po_unquote(m.group(2))
            active = ("msgstr_plural", idx)
            continue

        if line.startswith('"') and active:
            frag = po_unquote(line)
            field, idx = active
            if field == "msgstr_plural":
                current[field][idx] = current[field].get(idx, "") + frag
            else:
                current[field] = current.get(field, "") + frag
            continue

    flush()
    return entries


def po_key(entry: dict[str, Any]) -> tuple[str, str]:
    return (entry.get("msgctxt", ""), entry.get("msgid", ""))


def validate_po(source_path: Path, target_path: Path, issues: list[Issue], strict_newlines: bool) -> None:
    src = parse_po(source_path)
    dst = parse_po(target_path)
    src_map = {po_key(e): e for e in src}
    dst_map = {po_key(e): e for e in dst}

    for key in src_map.keys() - dst_map.keys():
        add(issues, "error", "MISSING_ENTRY", repr(key), "PO entry missing from translation")
    for key in dst_map.keys() - src_map.keys():
        add(issues, "error", "EXTRA_ENTRY", repr(key), "PO entry exists only in translation")

    if [po_key(e) for e in src] != [po_key(e) for e in dst] and set(src_map) == set(dst_map):
        add(issues, "warning", "ENTRY_ORDER", "<po>", "PO entry order changed")

    for key in src_map.keys() & dst_map.keys():
        s, t = src_map[key], dst_map[key]
        label = f"msgid={key[1]!r}" if not key[0] else f"msgctxt={key[0]!r}, msgid={key[1]!r}"
        if s.get("msgid") != t.get("msgid"):
            add(issues, "error", "MSGID_CHANGED", label, "msgid changed")
        if s.get("msgctxt", "") != t.get("msgctxt", ""):
            add(issues, "error", "MSGCTXT_CHANGED", label, "msgctxt changed")
        if s.get("msgid_plural", "") != t.get("msgid_plural", ""):
            add(issues, "error", "MSGID_PLURAL_CHANGED", label, "msgid_plural changed")

        # Header entry is metadata rather than prose; skip identical-prose warning.
        is_header = s.get("msgid", "") == ""
        source_singular = s.get("msgstr") or s.get("msgid", "")
        target_singular = t.get("msgstr", "")
        if not t.get("msgstr_plural"):
            check_string(
                source_singular,
                target_singular,
                label + ".msgstr",
                issues,
                strict_newlines=strict_newlines,
                warn_identical=not is_header,
            )

        t_plural: dict[int, str] = t.get("msgstr_plural", {})
        if t_plural:
            plural_src = s.get("msgid_plural") or s.get("msgid", "")
            for idx, value in sorted(t_plural.items()):
                base = s.get("msgid", "") if idx == 0 else plural_src
                check_string(
                    base,
                    value,
                    f"{label}.msgstr[{idx}]",
                    issues,
                    strict_newlines=strict_newlines,
                    warn_identical=True,
                )


# ---------------------------- Apple .strings -------------------------------
APPLE_ENTRY_RE = re.compile(
    r'(?P<key>"(?:\\.|[^"\\])*")\s*=\s*(?P<value>"(?:\\.|[^"\\])*")\s*;',
    flags=re.S,
)


def parse_apple_strings(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8-sig")
    out: list[tuple[str, str]] = []
    for m in APPLE_ENTRY_RE.finditer(text):
        key = ast.literal_eval(m.group("key"))
        value = ast.literal_eval(m.group("value"))
        out.append((key, value))
    if not out and text.strip():
        raise ValueError("no Apple .strings entries could be parsed")
    return out


def validate_apple_strings(source_path: Path, target_path: Path, issues: list[Issue], strict_newlines: bool) -> None:
    src = parse_apple_strings(source_path)
    dst = parse_apple_strings(target_path)
    src_map = dict(src)
    dst_map = dict(dst)

    for key in src_map.keys() - dst_map.keys():
        add(issues, "error", "MISSING_KEY", key, "resource key missing from translation")
    for key in dst_map.keys() - src_map.keys():
        add(issues, "error", "EXTRA_KEY", key, "resource key exists only in translation")
    if [k for k, _ in src] != [k for k, _ in dst] and set(src_map) == set(dst_map):
        add(issues, "warning", "KEY_ORDER", "<strings>", "resource key order changed")

    for key in src_map.keys() & dst_map.keys():
        check_string(src_map[key], dst_map[key], key, issues, strict_newlines=strict_newlines)


# -------------------------------- XML --------------------------------------
TRANSLATABLE_XML_ATTRS = {
    "title", "label", "alt", "placeholder", "description", "summary", "tooltip", "hint", "text",
}


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def xml_child_path(parent: str, child: ET.Element, index: int) -> str:
    name = local_name(child.tag)
    ident = child.attrib.get("name") or child.attrib.get("id") or child.attrib.get("key")
    if ident:
        return f"{parent}/{name}[@id={ident!r}]"
    return f"{parent}/{name}[{index}]"


def validate_xml_nodes(
    s: ET.Element,
    t: ET.Element,
    path: str,
    issues: list[Issue],
    strict_newlines: bool,
) -> None:
    if s.tag != t.tag:
        add(issues, "error", "XML_TAG", path, f"tag changed ({s.tag!r} -> {t.tag!r})")
        return

    if set(s.attrib) != set(t.attrib):
        missing = set(s.attrib) - set(t.attrib)
        extra = set(t.attrib) - set(s.attrib)
        if missing:
            add(issues, "error", "XML_ATTR_MISSING", path, f"attributes missing: {sorted(missing)!r}")
        if extra:
            add(issues, "error", "XML_ATTR_EXTRA", path, f"attributes added: {sorted(extra)!r}")

    for attr in set(s.attrib) & set(t.attrib):
        src, dst = s.attrib[attr], t.attrib[attr]
        lname = local_name(attr)
        if lname in TRANSLATABLE_XML_ATTRS:
            check_string(src, dst, f"{path}@{lname}", issues, strict_newlines=strict_newlines)
        elif src != dst:
            add(issues, "error", "XML_STRUCT_ATTR_CHANGED", f"{path}@{lname}", f"structural attribute changed ({src!r} -> {dst!r})")

    # Element text is a candidate translation. Ignore formatting-only whitespace.
    s_text = s.text or ""
    t_text = t.text or ""
    if s_text.strip() or t_text.strip():
        check_string(s_text, t_text, path + ".text", issues, strict_newlines=strict_newlines)

    s_children = list(s)
    t_children = list(t)
    if len(s_children) != len(t_children):
        add(issues, "error", "XML_CHILD_COUNT", path, f"child count changed ({len(s_children)} -> {len(t_children)})")

    for i, (sc, tc) in enumerate(zip(s_children, t_children)):
        validate_xml_nodes(sc, tc, xml_child_path(path, sc, i), issues, strict_newlines)

    # Tail text can contain meaningful prose in mixed-content XML.
    s_tail = s.tail or ""
    t_tail = t.tail or ""
    if s_tail.strip() or t_tail.strip():
        check_string(s_tail, t_tail, path + ".tail", issues, strict_newlines=strict_newlines)


def validate_xml(source_path: Path, target_path: Path, issues: list[Issue], strict_newlines: bool) -> None:
    s_root = ET.parse(source_path).getroot()
    t_root = ET.parse(target_path).getroot()
    validate_xml_nodes(s_root, t_root, "/" + local_name(s_root.tag), issues, strict_newlines)


# -------------------------------- CSV --------------------------------------
def sniff_dialect(text: str, suffix: str) -> csv.Dialect:
    if suffix == ".tsv":
        return csv.excel_tab
    try:
        return csv.Sniffer().sniff(text[:8192], delimiters=",;\t|")
    except csv.Error:
        return csv.excel


def read_csv(path: Path) -> tuple[list[list[str]], csv.Dialect]:
    text = path.read_text(encoding="utf-8-sig", newline="")
    dialect = sniff_dialect(text, path.suffix.lower())
    return list(csv.reader(text.splitlines(), dialect=dialect)), dialect


def validate_csv(
    source_path: Path,
    target_path: Path,
    issues: list[Issue],
    strict_newlines: bool,
    columns: list[str] | None,
) -> None:
    src, src_dialect = read_csv(source_path)
    dst, dst_dialect = read_csv(target_path)

    if src_dialect.delimiter != dst_dialect.delimiter:
        add(issues, "error", "CSV_DELIMITER", "<csv>", f"delimiter changed ({src_dialect.delimiter!r} -> {dst_dialect.delimiter!r})")

    if len(src) != len(dst):
        add(issues, "error", "CSV_ROW_COUNT", "<csv>", f"row count changed ({len(src)} -> {len(dst)})")
    if not src or not dst:
        return

    if src[0] != dst[0]:
        add(issues, "error", "CSV_HEADER", "<header>", "header row changed")

    header = src[0]
    selected: set[int]
    if columns:
        missing = [c for c in columns if c not in header]
        for col in missing:
            add(issues, "error", "CSV_COLUMN_UNKNOWN", col, "requested validation column is not in the header")
        selected = {header.index(c) for c in columns if c in header}
    else:
        selected = set(range(len(header)))

    for r_idx, (srow, trow) in enumerate(zip(src[1:], dst[1:]), start=2):
        if len(srow) != len(trow):
            add(issues, "error", "CSV_COLUMN_COUNT", f"row {r_idx}", f"column count changed ({len(srow)} -> {len(trow)})")
        for c_idx in sorted(selected):
            if c_idx >= len(srow) or c_idx >= len(trow):
                continue
            col_name = header[c_idx] if c_idx < len(header) else str(c_idx)
            check_string(
                srow[c_idx],
                trow[c_idx],
                f"row {r_idx}.{col_name}",
                issues,
                strict_newlines=strict_newlines,
            )


# ------------------------------ dispatch ----------------------------------
def detect_format(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".json", ".arb"}:
        return "json"
    if suffix in {".yaml", ".yml"}:
        return "yaml"
    if suffix in {".po", ".pot"}:
        return "po"
    if suffix in {".resx", ".xml"}:
        return "xml"
    if suffix == ".strings":
        return "strings"
    if suffix in {".csv", ".tsv"}:
        return "csv"

    # Content sniffing for extensionless/generated files.
    head = path.read_text(encoding="utf-8-sig", errors="replace")[:4096].lstrip()
    if head.startswith(("{", "[")):
        return "json"
    if head.startswith("<?xml") or re.match(r"<[A-Za-z_:]", head):
        return "xml"
    if "msgid " in head and "msgstr" in head:
        return "po"
    if APPLE_ENTRY_RE.search(head):
        return "strings"
    raise ValueError(f"cannot detect supported format for {path}")


def validate(args: argparse.Namespace) -> list[Issue]:
    source = Path(args.source_file)
    target = Path(args.translated_file)
    if not source.is_file():
        raise FileNotFoundError(source)
    if not target.is_file():
        raise FileNotFoundError(target)

    fmt = args.format or detect_format(source)
    target_fmt = detect_format(target)
    if fmt != target_fmt and not (fmt == "json" and target_fmt == "json"):
        raise ValueError(f"source format is {fmt!r} but target appears to be {target_fmt!r}")

    issues: list[Issue] = []
    if fmt in {"json", "yaml"}:
        s = load_json_or_yaml(source, fmt)
        t = load_json_or_yaml(target, fmt)
        walk_structured(s, t, "", issues, strict_newlines=args.strict_newlines)
    elif fmt == "po":
        validate_po(source, target, issues, args.strict_newlines)
    elif fmt == "strings":
        validate_apple_strings(source, target, issues, args.strict_newlines)
    elif fmt == "xml":
        validate_xml(source, target, issues, args.strict_newlines)
    elif fmt == "csv":
        cols = [c.strip() for c in args.columns.split(",") if c.strip()] if args.columns else None
        validate_csv(source, target, issues, args.strict_newlines, cols)
    else:
        raise ValueError(f"unsupported format: {fmt}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_file")
    parser.add_argument("translated_file")
    parser.add_argument("--format", choices=["json", "yaml", "po", "xml", "strings", "csv"])
    parser.add_argument("--columns", help="CSV/TSV: comma-separated header names to validate as translatable columns")
    parser.add_argument("--strict-newlines", action="store_true", help="treat changed newline counts inside strings as errors")
    parser.add_argument("--json-report", help="write machine-readable validation report to this path")
    args = parser.parse_args()

    try:
        issues = validate(args)
    except Exception as exc:
        print(f"VALIDATION ERROR: {exc}", file=sys.stderr)
        return 2

    errors = sum(i.severity == "error" for i in issues)
    warnings = sum(i.severity == "warning" for i in issues)

    if args.json_report:
        report = {
            "source": args.source_file,
            "translated": args.translated_file,
            "errors": errors,
            "warnings": warnings,
            "issues": [asdict(i) for i in issues],
        }
        Path(args.json_report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not issues:
        print("VALIDATION PASSED — structure and protected tokens are intact; no review warnings found.")
        return 0

    print(f"VALIDATION FOUND {errors} ERROR(S) AND {warnings} WARNING(S):\n")
    for i, issue in enumerate(issues, 1):
        print(f"{i}. [{issue.severity.upper()}] {issue.path} — {issue.code}: {issue.message}")

    # Errors fail CI. Warnings alone return 1 as a deliberate review signal, matching
    # the skill's workflow: unresolved review findings should be inspected.
    return 1


if __name__ == "__main__":
    sys.exit(main())
