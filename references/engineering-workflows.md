# Engineering Workflows

Load only the workflow section matching the active task.

## Diagnose

Use for bugs, failing tests, crashes, and performance regressions:

1. Build a fast pass/fail reproduction loop before theorizing.
2. Reproduce the exact symptom (raise determinism with seeds, stress loops, or timing controls for flaky bugs).
3. Generate 3 to 5 ranked, falsifiable hypotheses.
4. Instrument or inspect one prediction at a time; use local code-graph queries only as hints and verify in source.
5. Fix the root cause rather than a local symptom; add a regression test at the public behavior boundary.
6. Re-run the original reproduction and remove all temporary instrumentation.

## TDD

Use for test-first features or regression fixes:

- Write one failing behavior test at a time against public interfaces.
- Implement only enough code to pass that test.
- Refactor only while green.
- Mock external boundaries (network, clock, filesystem, third-party APIs), not internal collaborators.
- Never overfit tests to private methods, internal call counts, or line numbers.

## Deep-Module Design and Architecture Improvement

Design **deep modules** (rich behavior behind a small interface at a clean seam):

- **Module**: any unit with an interface and implementation.
- **Interface**: everything callers and tests must know (types, invariants, ordering, error modes, configuration, performance).
- **Depth**: caller leverage per unit of interface complexity.
- **Seam**: location where behavior can vary via an **Adapter** without editing callers.
- **Locality**: related change, bugs, and tests stay in one place.

Checklist:

1. Apply the **deletion test**: if removing a module removes complexity, it was pass-through; if complexity spills into callers, it earned its keep.
2. Prefer accepting dependencies as parameters and returning values over hidden singletons or side effects.
3. Introduce a seam only when two real adapters exist (one adapter is a speculative seam).
4. Explore radically different interface shapes before committing when designing a core module.

## Domain Modeling

Maintain a compact `CONTEXT.md` or `GLOSSARY.md` for non-trivial domains:

- Define canonical domain terms, explicitly banned aliases, entity relationships, and unresolved ambiguities.
- Update the glossary as soon as planning resolves a term; keep architecture tradeoffs in ADRs, not the glossary.

## Two-Axis Code Review

Review diffs (`git diff <base>...HEAD`) along two independent axes so one cannot mask the other:

1. **Standards axis**: check documented repo standards (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`) plus a baseline of common code smells (duplicated logic, feature envy, data clumps, primitive obsession, repeated switches, shotgun surgery, divergent change, speculative generality, long message chains, middle-man pass-through, refused bequest, unclear names). Repo standards always override baseline heuristics; skip rules already enforced by linters.
2. **Spec axis**: check the originating issue/spec for missing requirements, unrequested scope creep, and subtle mismatches.

Present `Standards` and `Spec` findings separately without merging or cross-ranking them.

## Interactive Design Grilling

Use when a plan is ambiguous or needs stress-testing before implementation:

- Ask one focused decision question at a time, offering a recommended default.
- Inspect the codebase first whenever an answer is discoverable from source or config.
- Challenge overloaded terms against the glossary and probe concrete edge cases.

## Specs, Tracer-Bullet Tickets, and Plans

- **To Spec**: synthesize conversation and codebase exploration into a durable contract (Problem Statement, Solution, User Stories, Implementation Decisions, Testing Decisions, Out of Scope). Prefer existing high-level test seams; avoid brittle file paths or line numbers unless quoting a compact schema/state machine from a prototype.
- **To Tickets**: slice specs into **tracer-bullet vertical slices** (end-to-end across schema, logic, UI, and tests, each independently verifiable in one fresh session) with explicit `Blocked by` dependency edges.
- **Wide-refactor exception**: for codebase-wide mechanical renames/retypes that cannot stay green per vertical slice, sequence as **expand -> migrate in batches -> contract**.

## Implementation, PRs, Prototypes, Research, and Retros

- **Implement**: execute vertical slices cleanly, updating state/tests per slice.
- **Prototype**: throwaway code built solely to answer one risky logic/UI question; one run command, no production polish, delete or quarantine once answered.
- **Research**: verify facts against primary docs/code/tests; record verified citations and open gaps concisely.
- **PR summaries**: describe behavior delta, motivation, key design choices, verification commands run, and any follow-ups without padding.
- **Retro**: capture concrete process friction, root causes, and small actionable workflow improvements.
- **Human-only wizards**: when provisioning requires manual credentials, consoles, or cutover steps an agent cannot perform, generate a clear interactive checklist/script for the human rather than stalling.

## Writing Agent Instructions (`SKILL.md` / `AGENTS.md`)

- Treat descriptions and file pointers as **context pointers**: front-load trigger keywords and distinct branches; prune synonyms.
- Balance **context load** (always-loaded prompt tokens) vs **cognitive load** (human index); push branch-specific details behind progressive-disclosure pointers.
- Co-locate a concept's rules and caveats; split sequences only when later steps tempt premature completion.
- Use positive target phrasing over pure negation, reuse crisp domain terms, and delete no-ops that the model already follows by default.

## Git Guardrails and Pre-Commit Setup

- Never run `git push`, force push, `reset --hard`, `git clean`, destructive `branch -D`, or history rewrites unless explicitly authorized.
- When configuring hooks (`husky`, `lint-staged`, `pre-commit`), inspect existing configs first, merge rather than overwrite, detect the package manager from lockfiles, and verify a blocked/formatted test case.
