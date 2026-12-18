# Nexus-APCP: AI Project Context Protocol and Unified Agent Skill Suite

![Nexus-APCP social preview](./assets/nexus-apcp-social-preview.svg)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Version: 2.0.0](https://img.shields.io/badge/Version-2.0.0-informational)](./CHANGELOG.md)
[![Agent Skill](https://img.shields.io/badge/Agent--Skill-SKILL.md-purple)](./SKILL.md)
[![AI Workflow](https://img.shields.io/badge/Workflow-AI--assisted-blue)](#quick-start)
[![Context Engineering](https://img.shields.io/badge/Context-Engineering-green)](#what-nexus-apcp-solves)
[![Token Optimized](https://img.shields.io/badge/Token-Optimized-brightgreen)](#token-optimization-with-caveman-mode)

**Nexus-APCP** is an open-source **AI Project Context Protocol** and **progressive-disclosure Agent Skill suite** for developers who work with AI coding assistants, IDE agents, and large language models. It pairs durable repository memory (architecture rules, task state, decision logs, and delivery gates) with focused, on-demand engineering workflows so every AI session stays accurate without inflating context windows.

Use Nexus-APCP with **Claude Code, Cursor, Codex, ChatGPT, Gemini, GitHub Copilot, local LLMs, and multi-agent development workflows** to reduce context loss, repeated explanations, inconsistent code suggestions, and prompt bloat. It also gives teams a safe way to document AI tool and adapter differences without copying vendor system prompts into public repos.

> Security note: protocol templates may be public in this Nexus-APCP source repository, but downstream product repositories should keep installed Nexus-APCP operating files local or in an approved private/cloud knowledge base by default. Filled project-context files, backend maps, internal architecture diagrams, deployment maps, database internals, private threat models, and security runbooks should stay local/private unless sanitized and explicitly approved.

## Architecture Overview

Nexus-APCP supports two complementary adoption modes from a single canonical source: a lightweight **Agent Skill router** (`SKILL.md` + 13 `references/` modules) and a **profile-based protocol kit** (`apcp-install.py` / `apcp-init.py` + `apcp-gather.py`).

```mermaid
flowchart LR
    Repo["Nexus-APCP Repository"] --> Skill["Agent Skill Mode (SKILL.md)"]
    Repo --> Kit["Protocol Kit Mode (apcp-install.py / apcp-init.py)"]

    Skill --> Router["Task Router (13 on-demand references/)"]
    Router --> Agent["AI Coding Assistant"]

    Kit --> Profile["apcp-profile.json (11 Profiles + Ponytail Mode)"]
    Profile --> Gather["apcp-gather.py (--caveman / --target / --ponytail)"]
    Gather --> Bundle["PROMPT_READY.txt (Local Only)"]
    Bundle --> Agent

    Agent --> Gates["Verification Gates (validate-repo.py / validate_skill.py / unittest)"]
```

## What Nexus-APCP Solves

AI-assisted software development gets slower when every new model, chat, IDE agent, or pull request review starts from zero. Nexus-APCP creates a durable context layer and reusable skill router so the AI understands project boundaries before it writes code.

- **Unified Agent Skill suite**: `SKILL.md` routes tasks on demand to 13 focused `references/` modules covering two-axis code review, deep-module design, tracer-bullet tickets, subagent orchestration, trust-boundary security audits, defensive reverse-engineering routing, UI/UX design engineering (`ui-design-engineering` library selection, design tokens, anti-slop craft, and 5-lens accessibility audits), prose deslop, GEO/SEO (`llms.txt`), structured i18n localization, and Unity C# engineering.
- **Lean core context and YAGNI discipline**: the default `core` profile ships 8 lightweight files (~23 KB) including the Ponytail Decision Ladder (`YAGNI -> reuse -> stdlib -> native -> dependency -> local -> custom`) with configurable intensity (`off`, `lite`, `full`, `ultra`).
- **Persistent AI project context**: architecture, folder structure, conventions, security rules, and delivery gates stay in one reusable protocol.
- **Token optimization**: Caveman Mode keeps responses compact while preserving technical depth, and `apcp-gather.py --caveman` applies lossless whitespace compaction.
- **Profile-based context**: 11 project profiles keep unrelated protocols out of the active AI context.
- **Decision memory**: architecture decision records explain why choices were made and reduce refactor loops.
- **Task continuity**: `TASK_PROGRESS.yaml` tracks active work, sprint goals, checkpoints, and quality gates.
- **Model portability**: move between Claude, Cursor, Codex, ChatGPT, Gemini, Copilot, and local agents without rebuilding context.
- **Multi-AI and subagent coordination**: `rules/MACP_IMPLEMENTATION_GUIDE.md` and `references/orchestration.md` define intent scoping, narrow context handoffs, file-ownership boundaries, heartbeats, and conflict-control patterns.
- **Trust-boundary security and tooling defense**: supports `Guidance` vs `Full` security audits, zero-pollution secret x-rays, passive-data prompt-injection defense, static-first website backend rules, and SkillGuard verification gates.
- **AI tool adapter compatibility**: `rules/AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md` documents tool modes, capabilities, verification paths, and prompt hygiene without vendoring leaked or proprietary prompts.
- **Local code graph support**: `rules/CODEGRAPH_INTEGRATION_PROTOCOL.md` adds optional CodeGraph-compatible rules for local semantic code discovery, call tracing, impact analysis, and generated index hygiene.
- **Phase-gated delivery and lean design**: waterfall stack protocols, debloat guidance, README Mermaid flowcharts, safe file-structure refactors, and user-requested updater fit checks keep delivery disciplined.
- **Emoji-free, attribution-clean output**: `rules/EMOJI_POLICY.md` bans emoji in repository files and AI output, enforced alongside zero-personal-attribution, mojibake, secret-pattern, and link checks in `scripts/validate-repo.py`.
- **Safer publishing**: domain-specific ignore and local-exclude installers help prevent secrets, internal maps, customer data, generated context bundles, and downstream APCP operating files from leaking.

## Core Features

| Feature | What it does |
| :--- | :--- |
| AI Project Context Protocol | Keeps project identity, architecture, workflows, and constraints available to every AI session. |
| Unified Agent Skill Router | Loads `SKILL.md` (90 lines) first and pulls only task-matched modules from `references/` (13 modules) to preserve context budgets. |
| Ponytail Lazy-Senior-Dev Protocol | Enforces the Decision Ladder, YAGNI discipline, minimal-code review, and configurable intensity (`off`/`lite`/`full`/`ultra`) via `apcp-profile.json`. |
| Caveman Compression | Applies lossless bundle whitespace compaction and instructs AI assistants to answer with short, high-signal technical language. |
| Profile-Based Context | Selects `core`, `web`, `backend-api`, `cli`, `game`, `ai-rag`, `skills`, `security`, `design`, `content`, or `full` so project-irrelevant protocols stay out of the bundle. |
| ADR-style Decision Log | Records technical intent so agents do not undo settled architecture. |
| Task Progress YAML | Gives humans and agents a shared source of truth for status, priorities, and checkpoints. |
| AI Agent Skills Protocol | Defines reusable skill workflows for diagnosis, TDD, two-axis review (Standards vs Spec), deep modules, PRDs, tickets, handoff, and prototyping. |
| Multi-AI & Subagent Orchestration | Defines MACP handoffs, subagent contracts, file ownership, heartbeats, and provider-agnostic LLM bridge hygiene. |
| Security Audit & Defensive Routing | Adds trust-boundary evidence audits, zero-pollution secret x-rays, SkillGuard tooling checks, static-first website security, and defensive reverse-engineering routing. |
| UI/UX Design & Unity Protocols | Adds `ui-design-engineering` library selection (`pick-ui-library` tiered model), design tokens, anti-slop frontend craft, 5-lens accessibility/platform audits, lean app debloat guidance, and Unity C# / URP / DOTS engineering rules. |
| Prose Deslop, GEO/SEO & i18n | Provides AI-slop elimination, `llms.txt` discovery indexing, and mechanical placeholder/ICU validation via `scripts/validate_translation.py`. |
| AI Tool Adapter Compatibility | Defines safe adapter compatibility checks for AI coding assistants, model/tool drift, mode differences, verification paths, and prompt-source hygiene. |
| CodeGraph Integration Protocol | Defines local code knowledge graph setup, agent usage, staleness checks, and `.codegraph/` publishing hygiene. |
| README Mermaid Flowcharts | Adds high-level Mermaid flowchart guidance so project READMEs explain application flow, architecture boundaries, and onboarding paths visually. |
| File Structure Refactor Protocol | Guides safe folder reorganization for existing projects with iterative moves, compatibility wrappers, reference updates, and verification gates. |
| Delivery & Waterfall Protocols | Adds release gates and phase-gated contracts for web apps, backend services, AI/LLM products, games, mobile apps, DevOps, and mixed stacks. |
| Emoji Policy & GitHub Safety Rules | Enforces emoji-free output and broad local-exclude patterns for AI artifacts, protocol operating files, secrets, generated files, and private docs. |

## Unified Agent Skill Suite

Starting in **v2.0.0**, the repository ships as a ready-to-install progressive-disclosure Agent Skill anchored by [`SKILL.md`](./SKILL.md):

- **Core router**: [`SKILL.md`](./SKILL.md) defines 9 core invariants, rule priority, context-loading levels (`Minimal`, `Focused`, `Bootstrap`), git/external guardrails, and the task router.
- **13 on-demand `references/` modules**:
  - [`references/core-execution.md`](./references/core-execution.md) -- execution gates, Ponytail Decision Ladder, Karpathy behavioral discipline.
  - [`references/context-state.md`](./references/context-state.md) -- persistent project context, glossary, task state, ADRs, and handoffs.
  - [`references/engineering-workflows.md`](./references/engineering-workflows.md) -- diagnosis, TDD, two-axis code review, deep modules, domain modeling, specs/tickets, grilling, prototyping, and agent docs.
  - [`references/orchestration.md`](./references/orchestration.md) -- multi-agent delegation, intent scoping, subagent contracts, and provider-agnostic LLM bridges.
  - [`references/security-audit.md`](./references/security-audit.md) -- `Guidance` vs `Full` security audits, trust-boundary evidence, secret x-rays, and zero-pollution reviews.
  - [`references/security-reverse-routing.md`](./references/security-reverse-routing.md) -- defensive reverse-engineering scope locks and specialist routing.
  - [`references/design-systems.md`](./references/design-systems.md) -- `ui-design-engineering` library selection and design tokens, anti-slop web/app UI craft, 5-lens accessibility/platform audit, and monochrome industrial design.
  - [`references/prose-seo-localization.md`](./references/prose-seo-localization.md) -- prose deslop, 50-point rubric, technical SEO/GEO (`llms.txt`), and structured i18n localization.
  - [`references/gamedev-unity.md`](./references/gamedev-unity.md) -- Unity C# gameplay/editor rules, URP RenderGraph, UI Toolkit/uGUI, physics, Addressables, and DOTS/ECS.
  - [`references/repository-refactor.md`](./references/repository-refactor.md) -- expand-contract folder migrations and import/path safety.
  - [`references/product-protocols.md`](./references/product-protocols.md) -- debloat, algorithm discovery, waterfall gates, updater fit checks, and domain delivery.
  - [`references/templates.md`](./references/templates.md) -- reusable PRD, spec, ticket, ADR, handoff, and security finding templates.
  - [`references/source-map.md`](./references/source-map.md) -- mapping between `references/` modules and full Nexus-APCP kit files.
- **Bundled sub-skill**: [`skills/shadow-release-updater/`](./skills/shadow-release-updater/SKILL.md) -- signed version control and auto-update: code-free shadow release repos for private projects, ECDSA P-256/SHA-256 release signing, and Windows PowerShell, Android APK, .NET, and Linux/macOS client updaters.
- **Bundled skill helpers and metadata**: [`scripts/validate_skill.py`](./scripts/validate_skill.py), [`scripts/bootstrap_apcp.py`](./scripts/bootstrap_apcp.py), [`scripts/validate_translation.py`](./scripts/validate_translation.py), [`assets/`](./assets/apcp-profile.example.json), [`llms.txt`](./llms.txt), and [`ATTRIBUTIONS.md`](./ATTRIBUTIONS.md).

Validate the Agent Skill bundle locally at any time:

```bash
python scripts/validate_skill.py
```

## Quick Start

Clone the repository:

```bash
git clone https://github.com/AybarsBarut/Nexus-APCP.git
cd Nexus-APCP
```

### Option 1: Install a Project Profile

Choose a project profile and install only the relevant local agent context (or run the interactive setup wizard with `python scripts/apcp-init.py`):

```bash
python scripts/apcp-install.py --list-profiles
python scripts/apcp-install.py --target /your/project --profile core
```

The installer skips existing files unless `--overwrite` is passed, and writes `apcp-profile.json` so the gather script reuses the same profile without repeating flags. Use `--dry-run` before copying into an existing project.

#### Available Profiles

| Profile | Aliases | Focus |
| :--- | :--- | :--- |
| `core` | `default`, `minimal` | Lean 8-file core (~23 KB): project memory, task state, decisions, Ponytail, Caveman, and emoji rules. |
| `web` | -- | Frontend/web work with static-first backend safety, lean app guidance, and delivery gates. |
| `backend-api` | `api`, `backend` | API or service work with application security and delivery gates. |
| `cli` | -- | Command-line or developer-tool projects with delivery and optional updater fit checks. |
| `game` | -- | Game or simulation projects with algorithm/design discovery, Unity C# engineering, and delivery gates. |
| `ai-rag` | `rag` | AI, RAG, or data-assisted applications with discovery, security, and delivery gates. |
| `skills` | -- | Reusable agent workflows, tool adapter compatibility, and local code-graph guidance. |
| `security` | `sec` | Application security baseline, backend hardening, and domain gitignore rules. |
| `design` | `ui`, `frontend` | Frontend design rules, lean application debloat guidance, and Mermaid visual context. |
| `content` | `docs` | Documentation diagrams and reusable assistant prompt templates. |
| `full` | `all` | Every public Nexus-APCP protocol file. Use only when broad context is intentional. |

The canonical profile and install file inventory lives in [`scripts/apcp_core_files.py`](./scripts/apcp_core_files.py). Repository validation fails if the README, setup guide, gather bundle, installer, local excludes, or validator drift from that source.

For a downstream product repository, treat these copied files as local agent operating context by default. AI agents can read them from local paths, private cloud docs, or generated context bundles, but the public GitHub repository does not need to expose the AI workflow files unless you intentionally publish sanitized templates. If the public repo should not show these files, run `bash scripts/install-local-excludes.sh` or `powershell -ExecutionPolicy Bypass -File scripts/install-local-excludes.ps1` before any push; use a committed `.gitignore` block only when the public ignore rule itself is acceptable.

### Option 2: Generate an AI-Ready Context Bundle

```bash
cd /your/project
python scripts/apcp-gather.py --caveman
```

`scripts/apcp-gather.py` reads `apcp-profile.json` when present. Optional flags:

- `--profile <name>`: override the active profile (for example, `--profile web`).
- `--target <tool>`: tailor output formatting for `claude`, `cursor`, `codex`, `antigravity`, or `generic` (default).
- `--ponytail <mode>`: override Ponytail intensity (`off`, `lite`, `full`, `ultra`).
- `--output <path>`: write to a custom path instead of `PROMPT_READY.txt`.

Paste the generated `PROMPT_READY.txt` into your AI assistant, or start with [`MASTER_PROMPT.md`](./MASTER_PROMPT.md) or [`ZERO_SETUP_PROMPT.txt`](./ZERO_SETUP_PROMPT.txt).

### Agent Bootstrap Without Search Indexing

If you ask Codex, Claude, Cursor, ChatGPT, Gemini, or another AI agent to install Nexus-APCP in a different project, paste this from that project's root:

```markdown
Set up Nexus-APCP in this repository.

Do not rely on search-index snippets or memory. Use exact source files from:
https://github.com/AybarsBarut/Nexus-APCP

Source priority:
1. If network access is available, fetch files from:
   https://raw.githubusercontent.com/AybarsBarut/Nexus-APCP/master/
2. If raw GitHub access is unavailable, ask me for a local clone/path or pasted files.
3. If neither source is available, create only clearly marked placeholders and list what must be synced later.

Git command rule:
- Do not run `git status`, `git add`, `git commit`, `git push`, or other Git commands during setup unless I explicitly ask.
- Inspect files and folders directly first.
- If Git state is truly needed, explain why and ask before running the command.

Public repository rule:
- Install Nexus-APCP files for local or approved private/cloud agent context by default.
- Before any GitHub push, keep installed APCP files, generated context bundles, private task state, and internal maps out of the public repository unless I explicitly approve sanitized public templates.
- Prefer `.git/info/exclude` or a private global excludes file when the public GitHub repo should not reveal local AI workflow files.

Profile rule:
- Inspect the project type before choosing context.
- Start with `core` unless the project clearly matches `web`, `backend-api`, `cli`, `game`, `ai-rag`, `skills`, `security`, `design`, or `content`.
- Use `full` only when I explicitly ask for every public Nexus-APCP protocol.
- Keep task-specific protocols inactive unless they match the current project or current request.

Bootstrap files:
- Fetch `scripts/apcp_core_files.py`, `scripts/apcp-install.py`, and `scripts/apcp-gather.py` first when possible.
- Run `python scripts/apcp-install.py --list-profiles` to show supported profiles.
- If a local Nexus-APCP clone or source path is available, install from that source with `python /path/to/Nexus-APCP/scripts/apcp-install.py --target . --profile core`, replacing `core` with the selected profile.
- If only raw GitHub access is available, run `python scripts/apcp-install.py --list-files --profile core` after fetching the bootstrap scripts, then download those selected paths from the raw source and preserve their paths.
- The installer writes `apcp-profile.json`; keep it local/private by default.

Then inspect this project, customize placeholders, preserve secrets/private context, and run:
python scripts/apcp-gather.py --caveman
```

## Repository Contents

| File / Directory | Purpose |
| :--- | :--- |
| [`SKILL.md`](./SKILL.md) | Unified progressive-disclosure Agent Skill router with 13 `references/` modules. |
| [`references/source-map.md`](./references/source-map.md) | Index and mapping for the 13 progressive-disclosure skill modules under `references/`. |
| [`skills/shadow-release-updater/`](./skills/shadow-release-updater/SKILL.md) | Bundled sub-skill for signed version control and auto-update with code-free release repositories. |
| [`ATTRIBUTIONS.md`](./ATTRIBUTIONS.md) | MIT license notices for synthesized open-source engineering workflows. |
| [`llms.txt`](./llms.txt) | Machine-friendly repository and skill index for AI citation and discovery (GEO). |
| [`AI_PROJECT_CONTEXT_PROTOCOL.md`](./AI_PROJECT_CONTEXT_PROTOCOL.md) | Main project context template and operating rules. |
| [`TASK_PROGRESS.yaml`](./TASK_PROGRESS.yaml) | Task tracking, sprint status, checkpoints, and velocity metrics. |
| [`MASTER_PROMPT.md`](./MASTER_PROMPT.md) and [`ZERO_SETUP_PROMPT.txt`](./ZERO_SETUP_PROMPT.txt) | Ready-to-paste session bootstrap prompts. |
| [`rules/AI_MAIN.md`](./rules/AI_MAIN.md) | Execution orchestrator for AI sessions and workflow gates. |
| [`rules/DECISION_LOG_PROTOCOL.md`](./rules/DECISION_LOG_PROTOCOL.md) | Architecture decision record protocol for intent preservation. |
| [`rules/CONTEXT_OPTIMIZATION.md`](./rules/CONTEXT_OPTIMIZATION.md) | Strategies for large codebases, context windows, and token limits. |
| [`rules/PONYTAIL_LAZY_DEV_PROTOCOL.md`](./rules/PONYTAIL_LAZY_DEV_PROTOCOL.md) | Ponytail lazy-senior-dev Decision Ladder, YAGNI enforcement, and debt discipline. |
| [`rules/PONYTAIL_REVIEW_PROTOCOL.md`](./rules/PONYTAIL_REVIEW_PROTOCOL.md) | Minimal-code review and complexity audit rules. |
| [`rules/CAVEMAN_RULES.md`](./rules/CAVEMAN_RULES.md) | Token-efficient communication rules for concise AI output. |
| [`rules/EMOJI_POLICY.md`](./rules/EMOJI_POLICY.md) | Repository-wide and AI-wide ban on emoji usage, with a narrow user-approved temporary button icon exception. |
| [`rules/VISUAL_CONTEXT_MERMAID.md`](./rules/VISUAL_CONTEXT_MERMAID.md) | README Mermaid flowchart and visual context protocol for architecture, workflow, and state diagrams. |
| [`rules/AI_AGENT_SKILLS_PROTOCOL.md`](./rules/AI_AGENT_SKILLS_PROTOCOL.md) | Skill-based AI agent workflows for diagnosis, TDD, two-axis review, deep modules, triage, PRDs, handoff, and prototyping. |
| [`rules/AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md`](./rules/AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md) | Safe compatibility protocol for AI tool modes, adapter files, model/tool drift, verification paths, and prompt-source hygiene. |
| [`rules/CODEGRAPH_INTEGRATION_PROTOCOL.md`](./rules/CODEGRAPH_INTEGRATION_PROTOCOL.md) | Optional CodeGraph-compatible local code knowledge graph workflow for semantic search, call tracing, impact analysis, and safe generated-index handling. |
| [`rules/FILE_STRUCTURE_REFACTOR_PROTOCOL.md`](./rules/FILE_STRUCTURE_REFACTOR_PROTOCOL.md) | Safe file and folder reorganization protocol for existing projects, including iterative migration and verification gates. |
| [`rules/WORKSPACE_SPECIFIC_DELIVERY_PROTOCOLS.md`](./rules/WORKSPACE_SPECIFIC_DELIVERY_PROTOCOLS.md) | Delivery gates by workspace type and product domain. |
| [`rules/MACP_IMPLEMENTATION_GUIDE.md`](./rules/MACP_IMPLEMENTATION_GUIDE.md) | Multi-AI Coordination Protocol for parallel model workflows, subagent handoffs, heartbeats, shared state, and conflict control. |
| [`rules/UPDATE_SYSTEM_RECOMMENDATION_PROTOCOL.md`](./rules/UPDATE_SYSTEM_RECOMMENDATION_PROTOCOL.md) | Fit-check protocol for recommending a lightweight update/version sync system only when user intent and project profile match. |
| [`rules/DOMAIN_SPECIFIC_GITIGNORE_PROTOCOLS.md`](./rules/DOMAIN_SPECIFIC_GITIGNORE_PROTOCOLS.md) | Safe publishing patterns for different technical domains. |
| [`templates/AI_ASSISTANT_PROMPT_TEMPLATES.md`](./templates/AI_ASSISTANT_PROMPT_TEMPLATES.md) | Prompt templates for common AI-assisted development scenarios. |
| [`templates/WEBSITE_BACKEND_SECURITY_OPTIMIZATION_PROTOCOL.md`](./templates/WEBSITE_BACKEND_SECURITY_OPTIMIZATION_PROTOCOL.md) | Static-first website backend security, API secret handling, database necessity, optimization, and penetration-test closure protocol. |
| [`templates/DEBLOAT_APPLICATION_GUIDE.md`](./templates/DEBLOAT_APPLICATION_GUIDE.md) | Lean application guide for reducing ads, hidden tracking, heavy dependencies, optional feature load, and resource usage. |
| [`templates/WATERFALL_DEVELOPMENT_PROTOCOL.md`](./templates/WATERFALL_DEVELOPMENT_PROTOCOL.md) | Phase-gated waterfall protocol with worked examples and web research rules for mixed stacks. |
| [`templates/DISCOVER_ALGORITHM_DESIGN_GUIDE.md`](./templates/DISCOVER_ALGORITHM_DESIGN_GUIDE.md) | Optional algorithm and design discovery guide for deeper problem exploration. |
| [`templates/FRONTEND_APPLICATION_DESIGN_PROTOCOL.md`](./templates/FRONTEND_APPLICATION_DESIGN_PROTOCOL.md) | Frontend application design, anti-slop craft, and 5-lens accessibility/platform audit protocol. |
| [`templates/UNIVERSAL_APPLICATION_SECURITY_PROTOCOL.md`](./templates/UNIVERSAL_APPLICATION_SECURITY_PROTOCOL.md) | Baseline application security protocol for API, web, AI, and service projects. |
| [`templates/GAME_UNITY_ENGINEERING_PROTOCOL.md`](./templates/GAME_UNITY_ENGINEERING_PROTOCOL.md) | Unity C# gameplay, rendering, UI, physics, Addressables, and DOTS/ECS protocol. |
| [`SETUP_GUIDE.md`](./SETUP_GUIDE.md) | Step-by-step setup instructions. |
| [`CHANGELOG.md`](./CHANGELOG.md) | Release history and SemVer notes for public protocol-kit versions. |
| [`docs/RELEASE_PROCESS.md`](./docs/RELEASE_PROCESS.md) | Release checklist, SemVer policy, metadata update rules, and tag guidance. |
| [`docs/REPOSITORY_LAYOUT.md`](./docs/REPOSITORY_LAYOUT.md) | Repository layout policy for root protocols, docs, examples, and adapter files. |
| [`scripts/apcp_core_files.py`](./scripts/apcp_core_files.py) | Canonical file list and profile definitions shared by gather, installer, excludes, and validation checks. |
| [`scripts/apcp-install.py`](./scripts/apcp-install.py) and [`scripts/apcp-init.py`](./scripts/apcp-init.py) | Profile-aware installer and interactive setup wizard for target projects. |
| [`scripts/apcp-gather.py`](./scripts/apcp-gather.py) | Profile-aware context packer that generates `PROMPT_READY.txt`. |
| [`scripts/bootstrap_apcp.py`](./scripts/bootstrap_apcp.py) | Optional local context initializer for Agent Skill workflows (never overwrites existing files). |
| [`scripts/validate-repo.py`](./scripts/validate-repo.py) and [`scripts/validate_skill.py`](./scripts/validate_skill.py) | Automated repository health validator (18 checks) and Agent Skill bundle validator. |
| [`scripts/validate_translation.py`](./scripts/validate_translation.py) | Mechanical syntax and placeholder/ICU validator for localized files. |
| [`scripts/install-local-excludes.sh`](./scripts/install-local-excludes.sh) and [`scripts/install-local-excludes.ps1`](./scripts/install-local-excludes.ps1) | Local Git exclude installers for downstream repositories that should keep APCP operating files private. |
| [`tests/test_apcp_tools.py`](./tests/test_apcp_tools.py) | Unit test suite covering profile resolution, gather behavior, installer dry-run, init wizard, and validation helpers. |
| [`AGENTS.md`](./AGENTS.md) | Repository instructions for AI coding assistants and automation agents. |
| [`examples/`](./examples/README.md) | Sanitized starter kits for web apps, backend APIs, and AI/RAG systems. |

Adapter files such as `CODEX.md`, `CLAUDE.md`, `CURSOR.md`, `GEMINI.md`, and `COPILOT.md` are intentionally short tool-specific entry points. `AGENTS.md` is the repository source of truth; adapter files point back to it and add only tool-specific startup notes when needed.

## How Nexus-APCP Works

1. **Capture project truth** in `AI_PROJECT_CONTEXT_PROTOCOL.md`: architecture, modules, conventions, security boundaries, tooling, and delivery rules.
2. **Track execution state** in `TASK_PROGRESS.yaml`: active tasks, priorities, estimates, dependencies, and quality gates.
3. **Preserve decisions** in `rules/DECISION_LOG_PROTOCOL.md`: accepted tradeoffs, rejected paths, and architectural intent.
4. **Apply minimal-change discipline** with `rules/PONYTAIL_LAZY_DEV_PROTOCOL.md` and `SKILL.md`: follow the Decision Ladder (`YAGNI -> reuse -> stdlib -> native -> dependency -> local -> custom`) and verify every non-trivial change.
5. **Load focused skills on demand** with `SKILL.md` and `references/`: keep active context narrow by loading only the module matching the current task.
6. **Package selected context** with `scripts/apcp-gather.py`: combine the active project profile into one prompt-ready bundle tailored to your AI tool.
7. **Coordinate parallel models** with `rules/MACP_IMPLEMENTATION_GUIDE.md` and `references/orchestration.md`: enforce intent scoping, narrow handoffs, file ownership, and conflict rules.
8. **Document AI tool compatibility** with `rules/AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md`: track assistant modes, tool access, adapter files, verification paths, and safe prompt-source boundaries.
9. **Use local code intelligence** with `rules/CODEGRAPH_INTEGRATION_PROTOCOL.md`: when a `.codegraph/` index exists, prefer targeted graph discovery before broad file scans, then verify against source and tests.
10. **Add README visual context** with `rules/VISUAL_CONTEXT_MERMAID.md`: include a safe, high-level Mermaid flowchart in project READMEs for faster human and AI orientation.
11. **Refactor existing file layouts safely** with `rules/FILE_STRUCTURE_REFACTOR_PROTOCOL.md`: move files iteratively, update references, and prove old code still runs from the new structure.
12. **Apply profile or task-specific protocols** only when needed for release gates, security audits, UI craft, prose/i18n quality, Unity engineering, stack contracts, updater fit checks, or lean app defaults.
13. **Enforce output hygiene and compact sessions** with `rules/EMOJI_POLICY.md` and `rules/CAVEMAN_RULES.md`: keep docs, code, generated bundles, and AI responses emoji-free and token-efficient.

## Ideal Use Cases

- AI-assisted software development teams using Claude Code, Cursor, Codex, ChatGPT, Gemini, Copilot, or local LLMs.
- Solo developers who want a reusable AI memory layer and Agent Skill suite across projects.
- Agencies and freelancers who switch between many client repositories.
- AI agent workflows that need stable instructions, delivery gates, and handoff state.
- Open-source maintainers who want contributors and AI assistants to follow the same architecture rules.
- Teams that want repeatable AI agent skills for debugging, TDD, two-axis code review, security audits, UI/UX audits, localization, and Unity engineering.
- Teams comparing or supporting multiple AI coding tools without copying private or leaked prompt text.
- Teams that want lean, privacy-respecting, dependency-conscious application defaults.
- Teams practicing context engineering, prompt engineering, ADRs, and token-optimized development.

## Token Optimization With Caveman Mode

Nexus-APCP includes the Caveman Protocol (`rules/CAVEMAN_RULES.md`): short, direct, fragment-based technical communication for lower token cost and faster AI collaboration. When `scripts/apcp-gather.py --caveman` builds `PROMPT_READY.txt`, it also applies lossless whitespace compaction to the bundled files by trimming trailing whitespace and collapsing repeated blank lines. It does not remove rules or summarize protocol text.

Normal AI style:

> I reviewed the authentication middleware and noticed a potential security flaw in the token validation logic. I recommend adding a null check before accessing the user property.

Caveman Mode:

> Auth middleware bug. Token validation lacks user null guard. Fix: add guard clause before access.

Same technical meaning, fewer tokens, easier scanning.

Activate it by running `python scripts/apcp-gather.py --caveman`, adding `PROTOCOL: CAVEMAN` to the active session, or asking the assistant to use Caveman Mode. Ask for normal detail or set `CAVEMAN_MODE: false` to suspend it.

## Versioning And Releases

See [`CHANGELOG.md`](./CHANGELOG.md) for release history (including **v2.0.0**) and [`docs/RELEASE_PROCESS.md`](./docs/RELEASE_PROCESS.md) for the release checklist. Nexus-APCP uses SemVer for public protocol-kit releases; `codemeta.json` and `CITATION.cff` version values should match a reviewed Git tag and GitHub release once that release is published.

This repository is a protocol kit and Agent Skill bundle with helper scripts. It is not packaged as an installable CLI unless a future release adds a `pyproject.toml`, entry points, tests, and release artifacts for commands such as `nexus-apcp gather`.

## Recommended GitHub Topics

For better GitHub discovery, use these repository topics:

`ai`, `ai-assisted-development`, `ai-agents`, `ai-agent-skills`, `context-engineering`, `prompt-engineering`, `llm`, `claude-code`, `cursor-ai`, `chatgpt`, `gemini`, `github-copilot`, `developer-productivity`, `token-optimization`, `architecture-decision-records`, `adr`, `documentation`, `software-development`, `devtools`, `open-source`

See [`docs/SEO_CHECKLIST.md`](./docs/SEO_CHECKLIST.md) for the full repository SEO/GEO checklist and metadata source of truth.

## Community and Maintenance

Nexus-APCP includes the repository hygiene and local verification gates expected from an open-source protocol kit:

- [`CONTRIBUTING.md`](./CONTRIBUTING.md): contribution rules and public-safety checklist.
- [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md): community standards.
- [`SECURITY.md`](./SECURITY.md): private-context and vulnerability-reporting policy.
- [`SUPPORT.md`](./SUPPORT.md): where to ask for help and what to keep private.
- [`.github/pull_request_template.md`](./.github/pull_request_template.md): PR checklist for docs, protocol, security, and metadata changes.
- [`.github/ISSUE_TEMPLATE/`](./.github/ISSUE_TEMPLATE/): structured issue forms for bugs, docs, protocol suggestions, and security-sensitive process notes.
- [`scripts/validate-repo.py`](./scripts/validate-repo.py): local repository validator running 18 checks covering required files, Python syntax, PowerShell syntax, JSON/YAML/SVG parsing, `TASK_PROGRESS.yaml` schema, core file consistency, template hygiene, generated context hygiene, Markdown links and anchors, emoji policy, secret-pattern scanning, zero personal attribution, UTF-8 mojibake scanning, Agent Skill bundle validation, and context gathering.

Run local validation and unit tests:

```bash
python scripts/validate-repo.py
python scripts/validate_skill.py
python -m unittest discover -s tests -v
```

## FAQ

### Is Nexus-APCP a prompt template, a protocol, or an Agent Skill?

It is both a **protocol kit** and a **progressive-disclosure Agent Skill** (`SKILL.md` + 13 `references/` modules). Prompt templates are included, but the main value is the shared project context, task state, decision history, safety rules, and repeatable AI engineering workflows.

### Is Nexus-APCP a CLI?

No. Nexus-APCP is a protocol kit and Agent Skill bundle with helper scripts for installation, gathering, translation checking, and validation. Treat CLI packaging as a future release decision, not a current install surface.

### Does it work with any AI coding assistant?

Yes. Nexus-APCP is model-agnostic and works with hosted assistants, IDE agents, CLI agents, Agent Skills-compatible tools, local LLMs, and multi-agent workflows.

### Is filled project context safe to publish?

Usually no. Filled project context can expose internal architecture, deployment topology, database internals, secrets, private prompts, security assumptions, and local AI workflow details. In downstream product repositories, keep installed APCP operating files local or in approved private/cloud knowledge bases by default. Publish sanitized templates, not private implementation maps.

### Why use YAML for task tracking?

YAML is easy for humans to read, easy for AI models to update, and structured enough to keep task status consistent across sessions.

## Related Keywords

AI project context protocol, context engineering, AI-assisted development, AI coding assistant workflow, AI agent skills, progressive disclosure agent skill, skill-based agent workflows, Ponytail decision ladder, two-axis code review, AI tool adapter compatibility, AI coding tool compatibility, local code graph, semantic code search, code intelligence, impact analysis, model tool drift, prompt-source hygiene, prompt engineering, LLM project memory, AI agent handoff, subagent orchestration, token optimization, Mermaid flowchart, README architecture diagram, file structure refactor, repository reorganization protocol, architecture decision records, ADR protocol, trust-boundary security audit, website backend security protocol, secure web development, backend optimization, waterfall development protocol, phase-gated delivery, stack combination documentation, application debloat guide, lean application design, prose deslop, GEO llms.txt, structured i18n localization, Unity C# engineering protocol, Claude Code workflow, Cursor AI workflow, Codex workflow, ChatGPT coding workflow, Gemini coding workflow, GitHub Copilot workflow, developer productivity toolkit.

## License

Distributed under the MIT License. See [`LICENSE`](./LICENSE) and [`ATTRIBUTIONS.md`](./ATTRIBUTIONS.md) for details.

**Nexus-APCP: stable project memory and unified engineering skills for AI-native software development.**
