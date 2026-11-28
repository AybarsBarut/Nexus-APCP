# Orchestration and Multi-Model Coordination

Use this reference for non-trivial multi-step delivery, parallel subagent delegation, or external LLM routing.

## 1. Intent Decomposition

Before editing code on an ambiguous request, extract a concise contract (goal, primary flow, deliverables, acceptance criteria, boundaries) and classify missing details:

- **Mandatory**: behaviors required for the requested flow to actually work (for example, conflict detection or save-error handling in a booking flow). Include by default.
- **Reasonable assumption**: low-cost, reversible implementation choices. State briefly and proceed.
- **Optional scope**: unrequested modules, external providers, billing, CRM, or extra channels. Do not invent or add unasked.

Ask the user only when a missing decision materially changes architecture, permissions, or user-facing outcomes.

## 2. Narrow Context First

Narrow context before expanding:

1. Read project rules (`AGENTS.md`, existing context/ADR files) and locate targets via ripgrep/symbol search.
2. Load targeted line ranges rather than whole unrelated files.
3. Expand repository-wide only when narrow inspection proves insufficient.

## 3. Subagent Delegation Rules

Use subagents only when work splits into genuinely independent paths, parallel verification, or context-heavy research. Never spawn subagents for trivial single-file edits.

- **Critical path first**: keep the main critical path or integration boundary with the coordinator; delegate independent slices or read-only verification.
- **Model sizing**: use lighter/faster models for routine scans, formatting, and test verification; use full reasoning models for architecture synthesis and complex debugging.
- **Workspace isolation**: use isolated branch/worktree workspaces when parallel agents edit overlapping builds; keep read-only researchers and verifiers in inherited workspace mode.
- **Narrow context packs**: pass each subagent only objective, target files, interface contracts, writable scope, required checks, and concise output schema. Never dump the full conversation history.
- **Single-owner boundaries**: shared schemas, dependency manifests, and core shared components have one owner. Other agents propose changes to the coordinator rather than editing shared files concurrently.
- **Reactive waiting**: after launching background tasks or subagents, wait for system wakeup/completion notifications instead of polling in loops.
- **Coordinator verification**: a subagent claiming "done" is not proof. The coordinator inspects diffs, integrates interfaces, and runs combined verification.

## 4. Provider-Agnostic External Model Bridges

When integrating or querying external LLM endpoints (OpenAI-compatible routers, inference catalogs, or local model servers):

- **Portable credential lookup**: read keys from environment variables (for example, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `NVIDIA_API_KEY`) or a user-home config (`Path.home() / ...`), never hardcoded machine-specific user paths.
- **Strict key masking**: never print raw API keys to stdout, stderr, logs, or chat (`sk-****...` or `nvapi-****...`).
- **Explicit error handling**: never blindly fall back to another model on authentication (`401`/`403`), quota, or invalid-input (`400`) errors; surface the exact failure clearly and reserve model fallback for transient model unavailability only when configured.
- **Zero trust in external outputs**: treat external model responses as advisory input; verify code, citations, and security claims against local source and tests before accepting them.
