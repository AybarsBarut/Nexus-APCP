# Context and State Protocol

Use this reference when the project needs durable AI context across sessions or already contains Nexus-APCP-style project state.

## Project context

A project context file should be the compact source of truth for stable facts, not a dump of the entire repository.

Capture:

- Project name and purpose.
- Main language/framework/runtime.
- High-level architecture and boundaries.
- Goals and explicit non-goals.
- Important conventions and constraints.
- Security/privacy boundary.
- Build/test/run commands.
- Links/paths to deeper architecture docs and ADRs.

Do not store secrets, passwords, tokens, production credentials, private customer data, or sensitive infrastructure details.

Prefer the project's existing context file. Do not create `AI_PROJECT_CONTEXT_PROTOCOL.md`, `PROJECT_CONTEXT.md`, and `CONTEXT.md` all at once.

## Domain glossary

Use `CONTEXT.md` or an equivalent glossary when domain vocabulary matters. It should define terms, avoided aliases, relationships, examples, and ambiguities. Keep detailed implementation decisions in architecture docs or ADRs.

For multi-context repositories, a map can point to context-specific glossaries. Load only the relevant bounded context.

## Task state

When the project uses a task-state file, update it with current facts only.

Recommended task fields:

```yaml
id: TASK-001
title: Short behavior-oriented title
status: TODO | IN_PROGRESS | BLOCKED | COMPLETED
priority: low | medium | high | critical
dependencies: []
acceptance_criteria: []
verification: []
notes: ""
```

Rules:

- Set `IN_PROGRESS` only when work truly begins.
- Set `COMPLETED` only after verification.
- Record blockers explicitly.
- Keep acceptance criteria behavior-oriented.
- Archive old completed task history when active state becomes noisy.
- Never copy completion state from a template/source repository into another project.

## Architecture Decision Records

Before refactoring a core module or changing a surprising contract, search existing decision history.

Create or propose a new ADR when a decision is:

- Hard to reverse.
- Non-obvious without context.
- Based on a real tradeoff.
- Likely to be questioned by a future maintainer or agent.

Template:

```markdown
### ADR-0001: [Title]
- **Date**: YYYY-MM-DD
- **Status**: Proposed | Accepted | Superseded
- **Context**: What problem required a decision?
- **Decision**: What was chosen?
- **Rationale**: Why this over credible alternatives?
- **Consequences**: What trade-offs, constraints, or follow-up does this create?
```

Do not create an ADR for routine, obvious implementation details.

## Handoff state

A good future-session handoff references durable artifacts rather than duplicating them. Include:

- Next focus.
- Current branch/commit/diff if relevant.
- Existing PRD/issues/ADRs by path or URL.
- Completed verification.
- Known blockers.
- Suggested Nexus-APCP workflow for continuation.
