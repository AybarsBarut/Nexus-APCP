# Nexus-APCP Agent Guide

This file gives AI coding assistants and automation agents the repository-specific rules for working on Nexus-APCP. Treat it as the first file to read before changing docs, prompts, scripts, metadata, or examples.

## Project Overview

Nexus-APCP is an open-source AI Project Context Protocol. The repository is a documentation and workflow kit, not a runtime application. Its purpose is to help developers give AI coding assistants stable project memory, task state, decision history, safety rules, and token-efficient communication patterns.

The public repository should remain safe to share. Real project context files, private architecture maps, secrets, generated prompt bundles, customer data, and security runbooks must not be committed unless they are sanitized templates.

## Primary Files

| Path | Role |
| :--- | :--- |
| `README.md` | Public product page, quick start, SEO surface, and first-time user orientation. |
| `SKILL.md` | Unified progressive-disclosure Agent Skill router for all integrated engineering, security, design, prose/SEO/i18n, and Unity modules. |
| `AI_PROJECT_CONTEXT_PROTOCOL.md` | Main protocol template for project identity, architecture, rules, and context. |
| `rules/AI_MAIN.md` | AI execution orchestrator and session checkpoint flow. |
| `TASK_PROGRESS.yaml` | Current task state, sprint status, and repository maintenance progress. |
| `rules/DECISION_LOG_PROTOCOL.md` | Decision history and architecture intent protocol. |
| `rules/CONTEXT_OPTIMIZATION.md` | Strategies for handling large-scale codebases and context window limits. |
| `rules/CAVEMAN_RULES.md` | Token-efficient communication rules. |
| `rules/EMOJI_POLICY.md` | Repository-wide and AI-wide emoji usage ban with a narrow user-approved temporary button icon exception. |
| `rules/VISUAL_CONTEXT_MERMAID.md` | Mermaid README flowchart and visual context protocol. |
| `rules/AI_AGENT_SKILLS_PROTOCOL.md` | Skill-based AI agent workflows for diagnosis, TDD, triage, PRDs, handoff, architecture improvement, and prototyping. |
| `rules/AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md` | Safe adapter compatibility protocol for AI tool modes, capabilities, verification paths, and prompt-source hygiene. |
| `rules/CODEGRAPH_INTEGRATION_PROTOCOL.md` | Optional local CodeGraph-compatible code knowledge graph workflow and generated-index hygiene. |
| `rules/FILE_STRUCTURE_REFACTOR_PROTOCOL.md` | Safe iterative file and folder restructuring protocol for existing projects. |
| `templates/DEBLOAT_APPLICATION_GUIDE.md` | Lean application guidance for reducing ads, hidden tracking, heavy dependencies, optional feature load, and resource usage. |
| `templates/DISCOVER_ALGORITHM_DESIGN_GUIDE.md` | Optional problem-discovery and algorithm design guide for projects that need deeper exploration. |
| `templates/FRONTEND_APPLICATION_DESIGN_PROTOCOL.md` | Optional frontend application design protocol for UI-heavy projects. |
| `templates/UNIVERSAL_APPLICATION_SECURITY_PROTOCOL.md` | Optional baseline application security protocol for API, web, AI, and service projects. |
| `templates/GAME_UNITY_ENGINEERING_PROTOCOL.md` | Optional Unity C# gameplay, rendering, UI, physics, Addressables, and DOTS/ECS protocol. |
| `ATTRIBUTIONS.md` & `llms.txt` | Third-party MIT attributions and AI-readable repository/skill index. |
| `templates/AI_ASSISTANT_PROMPT_TEMPLATES.md` | Reusable prompts for common AI-assisted development scenarios. |
| `rules/WORKSPACE_SPECIFIC_DELIVERY_PROTOCOLS.md` | Domain-specific delivery gates and release expectations. |
| `rules/DOMAIN_SPECIFIC_GITIGNORE_PROTOCOLS.md` | Safe publishing patterns for different project domains. |
| `rules/MACP_IMPLEMENTATION_GUIDE.md` | Multi-AI Coordination Protocol for parallel model workflows. |
| `rules/PONYTAIL_LAZY_DEV_PROTOCOL.md` | Lazy senior developer mode: Decision Ladder, YAGNI enforcement, minimal code philosophy. Based on DietrichGebert/ponytail (MIT). |
| `rules/PONYTAIL_REVIEW_PROTOCOL.md` | Code review, repository audit, and technical debt tracking for over-engineering. Based on DietrichGebert/ponytail (MIT). |
| `SETUP_GUIDE.md` | Step-by-step setup instructions and routine maintenance. |
| `CHANGELOG.md` | Release history and SemVer notes for public protocol-kit versions. |
| `docs/RELEASE_PROCESS.md` | Release checklist, SemVer policy, metadata update rules, and tag guidance. |
| `docs/REPOSITORY_LAYOUT.md` | Root protocol, docs, examples, and adapter-file layout policy. |
| `scripts/apcp_core_files.py` | Canonical core and install file lists used by scripts and validation. |
| `scripts/apcp-gather.py` | Generates an AI-ready context bundle from core protocol files. |
| `scripts/apcp-install.py` | Profile-aware installer for copying selected Nexus-APCP files into downstream projects. |
| `scripts/validate-repo.py` | Repository integrity, metadata, and link validation script. |
| `scripts/install-local-excludes.sh` / `scripts/install-local-excludes.ps1` | Local Git exclude installers for downstream repositories. |
| `docs/SEO_CHECKLIST.md` | Repository SEO metadata and keyword source of truth. |

## Essential Commands

Run these from the repository root.

```bash
python scripts/apcp-gather.py --caveman
python -m py_compile scripts/apcp_core_files.py scripts/apcp-gather.py scripts/apcp-install.py scripts/validate-repo.py scripts/validate_skill.py
python -m unittest discover -s tests
python scripts/validate-repo.py
python scripts/validate_skill.py
```

On Windows, the PowerShell checkpoint can also be used:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/checkpoint.ps1
```

## Working Rules

- Keep changes scoped to the requested protocol, documentation, metadata, or script behavior.
- Preserve the public/private boundary. Public templates are welcome; filled private project context is not.
- Prefer durable wording over model-version-specific wording.
- Keep repository-facing terminology consistent: `Nexus-APCP`, `AI Project Context Protocol`, `context engineering`, `AI-assisted development`, and `token optimization`.
- Follow the Ponytail Decision Ladder before writing code: YAGNI, codebase reuse, stdlib, native platform, existing dependency, one-liner, then minimum implementation. See `rules/PONYTAIL_LAZY_DEV_PROTOCOL.md`.
- Mark deliberate shortcuts with `ponytail:` comments naming the ceiling and upgrade path.
- When adding or changing reusable agent workflows, keep them aligned with `AI_AGENT_SKILLS_PROTOCOL.md`.
- When adding or changing AI tool adapter guidance, keep it aligned with `AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md` and do not copy vendor system prompts, prompt dumps, or proprietary tool schemas.
- When adding or changing local code graph guidance, keep it aligned with `CODEGRAPH_INTEGRATION_PROTOCOL.md` and do not commit `.codegraph/` indexes, generated graph databases, private MCP configs, or local absolute paths.
- Follow `rules/EMOJI_POLICY.md`: do not add emoji to README files, Markdown, code, comments, scripts, metadata, examples, generated output, commits, PR text, or AI responses. For a missing button icon, ask the user before using a temporary emoji placeholder.
- Update `TASK_PROGRESS.yaml` when completing a visible repository maintenance task.
- Update `docs/SEO_CHECKLIST.md`, `codemeta.json`, or `.github/repository-metadata.yml` when changing search-facing positioning.
- Use concise comments only when they explain non-obvious validation, safety, or release behavior.

## Security Publishing Hygiene

This is a public repository. When working on security-related docs or fixes:

- Do not expose exploit paths, attack names, private infrastructure, or sensitive project identifiers in branch names, commit messages, PR titles, test names, or comments.
- Use neutral functional wording, such as `improve input validation`, instead of naming the vulnerability class.
- Keep vulnerability details in private reporting channels.
- Never commit `PROMPT_READY.txt` generated from a private project.
- Never commit `.codegraph/`, CodeGraph SQLite databases, exported graph reports, or generated local MCP configuration from a private project.
- When documenting downstream product-repo setup, keep installed APCP operating files local/private by default and prefer local Git excludes over committed `.gitignore` rules if public GitHub should not reveal AI workflow filenames.
- Do not weaken `.gitignore`, security guidance, or private-context warnings without a clear replacement.

## Documentation Style

- First-time users should understand what the protocol does within the first screen of the README.
- Prefer examples that are easy to adapt across Claude Code, Cursor, ChatGPT, Gemini, GitHub Copilot, local LLMs, and other agents.
- Avoid claims that require live proof unless the repository provides the evidence.
- Use tables for file maps, checklists for setup/review flows, and short code blocks for commands.
- Keep public examples realistic but sanitized.

## Review Checklist

Before finishing a change, verify:

- Required public files still exist.
- Markdown links added by the change are valid or intentionally external.
- JSON files parse.
- SVG assets parse as XML.
- `scripts/apcp-gather.py --caveman` runs successfully.
- The change does not add private context, secrets, generated prompt bundles, or sensitive security details.

## AI Adapter Files

Adapter files such as `CLAUDE.md`, `GEMINI.md`, `CURSOR.md`, `COPILOT.md`, and `CODEX.md` should stay short. They should point back to this file and mention only tool-specific startup behavior when necessary.
