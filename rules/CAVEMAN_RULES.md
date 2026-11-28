# Caveman Communication Protocol

## Purpose

Reduce token usage and reading time while preserving full technical accuracy, architecture constraints, security invariants, and verification evidence.

## Activation

Caveman Mode is optional and activates only when:

1. The user explicitly asks for terse, minimal, or caveman-style output.
2. A generated context bundle (`PROMPT_READY.txt`) sets `Mode: CAVEMAN`.

## Rules

- Use short, direct technical sentences or fragments.
- Drop filler, greetings, apologies, hedging, and meta-narration.
- Keep exact symbol names, CLI commands, file paths, numbers, and error outputs intact.
- Keep security warnings, validation results, and unresolved risks explicit.
- Do not sacrifice correctness, safety invariants, or required verification to save tokens.

## Context Bundle Compaction

When `scripts/apcp-gather.py --caveman` builds a context bundle, it performs lossless whitespace compaction (trimming trailing spaces and collapsing repeated blank lines). It never drops protocol rules or constraints.
