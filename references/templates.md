# Nexus-APCP Templates

Use these only when the project does not already have an equivalent format.

## Spec

```markdown
## Problem Statement
[User-facing problem and impact.]

## Solution
[Behavior-level solution.]

## User Stories
- As a [role], I want [capability], so that [outcome].

## Implementation Decisions
- [Durable module interfaces, schemas, contracts, and tradeoffs. Avoid brittle file/line references.]

## Testing Decisions
- [Observable behavior and public test seams.]

## Out of Scope
- [Explicit non-goals.]
```

## Tracer-bullet ticket

```markdown
# <NN>: <Ticket title>

**What to build:** [End-to-end vertical behavior through all layers from the user's perspective.]

**Blocked by:** [Upstream ticket numbers/titles, or "None (can start immediately)".]

**Status:** ready-for-agent

- [ ] [Independent verifiable acceptance criterion]
- [ ] [Regression/boundary check]
```

## PRD

```markdown
# [Feature/Product Title]

## Problem Statement
[Who has what problem, and why it matters.]

## Solution
[Behavior-level solution.]

## Implementation Decisions
- [Durable interface/contract/config decisions.]

## Testing Decisions
- [Observable behavior and required verification.]

## Out of Scope
- [Explicit non-goals.]
```

## Security finding record

```markdown
### [SEVERITY] [Short behavior title]
- **Status**: confirmed | needs_validation
- **Principal & Boundary**: [lower-trust actor] -> [input] -> [control bypassed/missing] -> [affected resource]
- **Evidence**: [file:line trace or sandboxed reproduction command/output]
- **Smallest Effective Fix**: [concrete defensive change]
```

## Handoff

```markdown
# Handoff: [Focus]

## Next focus
[What the next session should do first.]

## Completed / Verification
- [Result and exact verification run]

## Remaining & Blockers
- [Task / unresolved blocker]

## Durable references
- Spec / Issues / ADRs / Branch: [path or URL]
```

## ADR

```markdown
### ADR-0001: [Title]
- **Date**: YYYY-MM-DD
- **Status**: Proposed | Accepted | Superseded
- **Context**: [Problem requiring a decision]
- **Decision**: [Chosen approach]
- **Rationale**: [Why this over alternatives]
- **Consequences**: [Trade-offs and follow-up]
```
