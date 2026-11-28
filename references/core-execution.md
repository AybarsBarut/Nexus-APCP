# Core Execution Protocol

This reference consolidates the Nexus-APCP execution orchestrator, context optimization strategy, Ponytail minimal-development rules, and general review gates.

## Session initialization

Use the narrowest applicable project context. Project evidence always overrides starter templates.

Default operating posture:

- Production-quality work proportional to the task.
- No simulated completion.
- Security and privacy boundaries remain active.
- Verification is required at the behavior boundary.
- Specialized protocols are conditional references, not standing instructions.

## Execution gates

1. Context sync: identify project identity, task, relevant decisions, relevant code/tests.
2. Plan ready: define smallest safe change and verification evidence.
3. Implementation: make scoped edits only.
4. Verification: run the narrowest strong checks, then broader checks when justified.
5. State update: write only current-project facts.
6. Delivery: summarize change, evidence, remaining risk.

## Context levels

### Minimal

Use for local fixes and tiny changes.

Load:

- Project identity and security constraints.
- The current task only.
- Affected files and tests.
- A relevant ADR only if the change touches a decided interface or architecture.

### Focused

Use for module or feature work.

Load:

- Core project context.
- Relevant module docs/glossary.
- Recent relevant ADRs.
- Affected source and tests.
- Targeted code-graph results if a trustworthy local index exists.

### Bootstrap

Use for a new session, broad review, architecture work, or a repository with weak documentation.

Load:

- Project context.
- Current task state.
- Decision history.
- Repo-level architecture/setup docs.
- Task-relevant protocols.

Do not select a broader context level merely because token budget is available.

## Minimal-change decision ladder

Evaluate each implementation in order:

1. YAGNI: remove or reject unnecessary scope.
2. Reuse existing code.
3. Use the standard library.
4. Use native platform capabilities.
5. Use an existing appropriate dependency.
6. Prefer a tiny local expression/change.
7. Add the minimum custom implementation.

Safety floor: never simplify away validation, error handling, authentication/authorization, accessibility, or data-loss prevention.

Prefer boring, obvious code over clever abstractions. Prefer deletion over addition when behavior remains correct.

## Root-cause rule

For bugs, inspect callers, affected state flow, and observable failure before patching. Avoid a local symptom fix that leaves the underlying contract broken.

## Surgical-diff rules

- Touch only files needed for the requested behavior.
- Match existing formatting and conventions.
- Do not refactor neighboring code without a task reason.
- Remove only dead code introduced or made obsolete by the change.
- Do not create an abstraction for a single use unless it materially improves correctness or testability.

## Verification selection

Choose the strongest cheap loop first:

- Reproduction command.
- Targeted test.
- Typecheck/lint.
- Build.
- Integration/smoke test.
- Broader suite.

For nondeterministic failures, increase reproduction rate with deterministic seeds, loops, timing controls, captured traces, or stress runs until the hypothesis can be falsified.

## Completion standard

Complete means:

- Desired behavior exists.
- Original bug/requirement can be demonstrated.
- Relevant checks pass.
- Temporary instrumentation/prototypes are removed or intentionally quarantined.
- Remaining uncertainty is stated rather than hidden.
