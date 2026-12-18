# Changelog

All notable changes to Nexus-APCP should be documented here.

Nexus-APCP follows SemVer for public protocol-kit releases. A version in `codemeta.json` or `CITATION.cff` should correspond to a Git tag and GitHub release once the reviewed release commit is published.

## [Unreleased]

- Add the `skills/shadow-release-updater/` sub-skill: signed version control and auto-update with code-free shadow release repositories, ECDSA P-256/SHA-256 release signing, and Windows PowerShell, Android APK, .NET, and Linux/macOS client updaters. Routed from `SKILL.md` and `references/product-protocols.md`.

## [2.0.0] - 2026-11-28

- Unify Nexus-APCP as both a profile-based protocol kit and a progressive-disclosure Agent Skill (`SKILL.md` + 13 `references/` modules + `ATTRIBUTIONS.md` + `llms.txt` + `scripts/validate_skill.py` + `scripts/bootstrap_apcp.py` + `scripts/validate_translation.py`).
- Synthesize workflows for two-axis code review, deep-module design, tracer-bullet tickets, subagent orchestration, trust-boundary security audits, zero-pollution secret x-rays, defensive reverse-engineering routing, anti-slop UI/5-lens accessibility audits, prose deslop, GEO/SEO, structured localization, and Unity engineering (`templates/GAME_UNITY_ENGINEERING_PROTOCOL.md`).
- Slim the default `core` profile to 8 lightweight files (~23.3 KB), add `skills`, `security`, `design`, and `content` profiles, create canonical `rules/CAVEMAN_RULES.md` and `rules/EMOJI_POLICY.md`, anonymize repository metadata, and harden `scripts/validate-repo.py` with `no-personal-attribution`, `no-mojibake`, and `skill-bundle` checks.
- Integrate Ponytail lazy-senior-dev protocol (Decision Ladder, YAGNI enforcement, code review, audit, and debt tracking) from DietrichGebert/ponytail. Adds `rules/PONYTAIL_LAZY_DEV_PROTOCOL.md` and `rules/PONYTAIL_REVIEW_PROTOCOL.md`. Ponytail intensity (`off`/`lite`/`full`/`ultra`) is configurable via `apcp-profile.json`. All AI adapter files updated with Decision Ladder references.
- Centralize the canonical APCP core file list for gather, validation, and documentation consistency.
- Add profile-based install and context gathering with `apcp-profile.json`, `scripts/apcp-install.py`, and default narrow `core` context.
- Add Caveman gather whitespace compaction and clarify that it is lossless, not rule-dropping summarization.
- Split CI validation into named checks through `scripts/validate-repo.py --only`.
- Add release process and repository layout docs, move the password hashing prompt into sanitized examples, and clean up example inventory docs.
- Add unit tests for profile selection, gather error handling, config filtering, and installer dry-run behavior.
- Harden repository validation with syntax checks, YAML parsing, generated artifact cleanup, Markdown anchor checks, and simple leak-pattern scanning.
- Add safer local-exclude and checkpoint workflows for downstream public repository hygiene.
- Add optional CodeGraph-compatible local code knowledge graph guidance for semantic discovery, call tracing, impact analysis, and generated index hygiene.

## [1.0.0] - 2026-05-19

- Initial public Nexus-APCP protocol kit release metadata.
- Includes project context, task progress, decision log, token optimization, AI agent skill, tool adapter, delivery, publishing, and setup guidance.
