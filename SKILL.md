---
name: nexus-apcp
description: Enforces the Nexus-APCP AI Project Context Protocol and unified engineering skill suite. Use for context engineering, task state, ADRs, minimal safe changes, TDD, bug diagnosis, two-axis code review, deep-module architecture, subagent orchestration, trust-boundary security audits, defensive reverse-engineering routing, UI/UX design systems, prose deslop, SEO/GEO, structured i18n localization, signed auto-update and release pipelines, and Unity game engineering.
license: MIT
compatibility: Works with Agent Skills-compatible coding assistants, IDE agents, and CLI tools. Git, code-graph, and multi-agent tools are optional and used only when available.
metadata:
  source: https://github.com/AybarsBarut/Nexus-APCP
  version: "2.0.0"
---

# Nexus-APCP

Nexus-APCP is a model-agnostic operating protocol and progressive-disclosure skill router for AI-assisted software engineering. It pairs durable project memory with focused execution workflows so agents stay accurate without inflating context.

Load `SKILL.md` first. Read only the references matched by the Task Router below.

## Core invariants

1. Current project code, tests, runtime behavior, and configuration override stale docs or templates.
2. Never expose secrets, private architecture, customer data, private prompt bundles, or local absolute paths in output or public commits.
3. Make the smallest safe change that satisfies the request (`YAGNI -> reuse -> stdlib -> native -> dependency -> local -> custom`).
4. Never simplify away input validation, error handling, authorization, accessibility, or data-loss protection.
5. Do not claim completion without verification evidence; report unverified paths honestly.
6. Preserve existing interfaces and accepted ADRs unless the user approves a change.
7. Do not invent tools or run unrequested destructive Git/external mutations.
8. Do not use emojis in code, docs, UI copy, commits, or agent responses unless explicitly requested.
9. Use terse/caveman output only when requested or configured by a context bundle.

## Rule priority

1. Current user request and explicit approvals.
2. Security, privacy, secret-handling, and public/private boundary rules.
3. Project-local context, source code, tests, task state, and accepted ADRs.
4. Task-matched Nexus-APCP reference modules.
5. General starter templates and optional checklists.

## Context loading

Select the narrowest sufficient context level before inspecting broadly:

| Level | Use when | Load |
| --- | --- | --- |
| Minimal | Small bug fix, localized edit | Project identity/security rules, current task, affected files/tests |
| Focused | Feature or module work | Core project context, module docs/glossary, recent ADRs, affected files/tests |
| Bootstrap | New session or broad architecture work | Full project context, task state, decision log, repo setup docs |

If the repo already has `AGENTS.md`, `PROJECT_CONTEXT.md`, `AI_PROJECT_CONTEXT_PROTOCOL.md`, `CONTEXT.md`, `TASK_PROGRESS.yaml`, or `docs/ADR/`, read existing files instead of creating duplicates.

## Task router

Read only the listed reference file when the task matches:

| Trigger | Read |
| --- | --- |
| Any non-trivial code edit, execution gates, Ponytail/Karpathy review | [core-execution.md](references/core-execution.md) |
| Persistent project context, glossary, task state, ADRs, handoff | [context-state.md](references/context-state.md) |
| Diagnose, TDD, two-axis review, deep modules, domain modeling, specs/tickets, grill, prototype, research, agent docs, git guardrails, pre-commit | [engineering-workflows.md](references/engineering-workflows.md) |
| Multi-agent delegation, intent scoping, subagent contracts, provider-agnostic LLM bridges | [orchestration.md](references/orchestration.md) |
| Security audit (`Guidance` vs `Full`), trust-boundary evidence, secret x-ray, zero-pollution review, hardening | [security-audit.md](references/security-audit.md) |
| Defensive reverse engineering, binary/mobile/firmware/cloud/forensic routing, scope locks | [security-reverse-routing.md](references/security-reverse-routing.md) |
| Web/app UI design, library selection (`ui-design-engineering`), design tokens, anti-slop craft, 5-lens accessibility/platform audit, monochrome industrial design | [design-systems.md](references/design-systems.md) |
| Prose rewriting, AI-slop removal, technical SEO/GEO (`llms.txt`), structured i18n localization | [prose-seo-localization.md](references/prose-seo-localization.md) |
| Unity C# gameplay/editor scripts, URP RenderGraph, UI Toolkit/uGUI, physics, Addressables, DOTS/ECS | [gamedev-unity.md](references/gamedev-unity.md) |
| File/folder restructuring, expand-contract migrations, path/import safety | [repository-refactor.md](references/repository-refactor.md) |
| Debloat, algorithm discovery, waterfall gates, updater fit checks, domain delivery | [product-protocols.md](references/product-protocols.md) |
| Version control, signed auto-update implementation, code-free shadow release repo, ECDSA release signing, Windows/Android/Linux client updaters | [shadow-release-updater](skills/shadow-release-updater/SKILL.md) |
| Reusable PRD, spec, ticket, ADR, handoff, security finding templates | [templates.md](references/templates.md) |
| Mapping between this skill and full Nexus-APCP kit files | [source-map.md](references/source-map.md) |

## Execution flow

1. **Load context**: Identify project stack, target behavior, constraints, and existing docs/ADRs.
2. **Analyze task**: Clarify goal, current vs desired behavior, constraints, risk surface, and required proof. Surface assumptions; ask only blocking questions.
3. **Select minimum path**: Apply the decision ladder; split risky work into independently verifiable vertical slices.
4. **Implement surgically**: Touch only required files, keep diffs clean, preserve existing conventions and public contracts.
5. **Verify**: Run targeted tests, typecheck/lint/build, runtime smoke checks, or domain checks (`scripts/validate_translation.py`, `scripts/validate_skill.py`).
6. **Update state & deliver**: Update durable project state only with verified facts; report what changed, what passed, and any residual risk.

## Git and external guardrails

- Never run `git push`, `--force`, `reset --hard`, `git clean`, destructive `branch -D`, broad `checkout`/`restore`, or external issue/PR mutations without explicit user authorization.
- Never overwrite existing hooks or agent configs without inspecting and merging them first.
- External skill catalog selection: install only narrow task-needed skills, verify scripts/hooks/secrets before enabling, and keep active prompt descriptions lean.

## Bundled helpers

- `scripts/bootstrap_apcp.py`: optional local context initializer (never auto-runs; never overwrites).
- `scripts/validate_skill.py`: validates this skill bundle, references, emoji ban, and zero personal attribution.
- `scripts/validate_translation.py`: mechanical syntax and placeholder/ICU validator for localized files.
- `assets/`: starter templates (`project-context.template.md`, `task-progress.template.yaml`, `apcp-profile.example.json`).
- See [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for MIT license notices.
