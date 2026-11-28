# Emoji Policy

## Core Rule

Do not use emoji characters anywhere in repository files or AI-generated outputs, including:

- Markdown documentation, READMEs, protocols, templates, and examples
- Source code, comments, commit messages, pull request titles, and issue text
- Configuration files, YAML, JSON, and generated context bundles
- Direct agent chat responses

All communication and documentation must remain technical, clear, and plain-text.

## Narrow Exception

A temporary emoji placeholder is permitted only inside a UI component when a button icon asset is missing AND the user explicitly approves that placeholder before use.

## Verification

Check repository compliance with:

```bash
python scripts/validate-repo.py --only emoji-policy
```
