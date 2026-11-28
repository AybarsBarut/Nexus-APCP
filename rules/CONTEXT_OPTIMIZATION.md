# Nexus-APCP Context Window Optimization Strategy

## The Problem
As a software project grows, the codebase and documentation eventually exceed the context window (token limit) of AI coding assistants, AI agents, and LLMs. This results in the AI "forgetting" critical rules or making inconsistent decisions.

## Modular Context Strategy

### Profile Filter
**Usage**: Before packaging context for a project.
- **Default**: `core`, loaded from `apcp-profile.json` when present (kept lean under ~6,000 tokens by isolating heavy reference protocols).
- **Project profiles**: `web`, `backend-api`, `cli`, `game`, `ai-rag`, `skills`, `security`, `design`, `content`, and `full`.
- **Rule**: Use the narrowest profile that matches the project. Add files through `include` only when the current task needs them, and remove unrelated files through `exclude`.
- **Token Impact**: prevents specialized protocols from entering the model context when they do not match the project.

### Level 1: Standard (Bootstrap Mode)
**Usage**: When bootstrapping a fresh conversation or a new project.
- **Files**: Full `AI_PROJECT_CONTEXT_PROTOCOL.md` + Full `TASK_PROGRESS.yaml`.
- **Token Impact**: ~3,000 - 5,000 tokens.

### Level 2: Focused (Deep Work Mode)
**Usage**: When working on a specific module for an extended period.
- **Rules**: `AI_PROJECT_CONTEXT_PROTOCOL.md` (Sections 1-6 only: Identity, Hierarchy, Imports, Security, Patterns, Git).
- **Module Context**: Only the specific documentation for the current module (e.g., `docs/USER_SERVICE.md`).
- **History**: The last 3 entries from the `docs/ADR/` (Decision Logs).
- **Optional Code Graph**: If `CODEGRAPH_INTEGRATION_PROTOCOL.md` is installed and a local `.codegraph/` index exists, use targeted symbol, caller, callee, route, or impact queries before broad file scans.
- **Token Impact**: ~2,000 tokens.

### Level 3: Minimal (Fix/Maintenance Mode)
**Usage**: Small bug fixes or minor updates.
- **Identity**: `AI_PROJECT_CONTEXT_PROTOCOL.md` (Section 1 and 2 only).
- **Task**: Only the specific `TASK-XXX` block from `TASK_PROGRESS.yaml`.
- **Current File**: The content of the file being fixed.
- **Optional Code Graph**: Use graph lookup only for the affected symbol or call chain, then inspect the exact file before editing.
- **Token Impact**: ~1,000 tokens.

## Context Archiving
When `TASK_PROGRESS.yaml` becomes too large:
1. Move completed tasks from the previous month to `docs/archive/TASKS_2024_Q1.yaml`.
2. Keep only the "Sprint Summary" and "Current Sprint" in the active file.

## AI Instructions
If you detect that the context is getting too large (e.g., truncated responses or confusion), suggest switching to **Level 2** or **Level 3** context.

When a local CodeGraph-compatible index is available, prefer graph discovery for navigation and impact questions, but treat source files and tests as the final authority.
