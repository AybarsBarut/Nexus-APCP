# Product and Delivery Protocol Router

This reference consolidates the optional protocol surface from the original Nexus-APCP repository. Use the relevant section only when the task clearly matches.

## Frontend application design

Use for UI-heavy web/app work.

Principles:

- Inspect the existing design system, layout, components, breakpoints, accessibility, and state model before redesigning.
- Preserve product vocabulary and established interaction patterns unless redesign is requested.
- Build responsive behavior deliberately rather than as a desktop afterthought.
- Keep accessibility, focus, keyboard behavior, contrast, semantic structure, and reduced-motion needs in scope.
- Reuse existing components/tokens before adding parallel UI primitives.
- Verify the real rendered state, not only source code.

## Website/backend security optimization

Use together with `security-publishing.md` for networked applications.

Focus on:

- Trust boundaries.
- Server-side authorization.
- Input/schema validation.
- Query safety.
- CORS/session/cookie policy.
- Rate limits and abuse controls.
- Error/log leakage.
- Dependency/config hardening.
- Release verification.

Do not turn a security review into offensive exploit instructions.

## Debloat application guide

Use when the user wants a smaller, faster, cleaner application.

Decision order:

1. Remove unused features/code/assets.
2. Reuse platform capability.
3. Remove duplicate dependencies.
4. Lazy-load optional heavy features only when needed.
5. Reduce telemetry/ads/tracking not required by the product.
6. Reduce startup/background work.
7. Measure size, latency, memory, and runtime impact before/after.

Do not remove accessibility, security, validation, recovery, or data-integrity behavior as “bloat.”

## Discover / algorithm design

Use when the problem itself is unclear or algorithm choice materially affects correctness/performance.

1. Restate the problem and constraints.
2. Identify inputs, outputs, invariants, and edge cases.
3. Establish a simple baseline.
4. Compare credible approaches by complexity and failure mode.
5. Prototype only the uncertain part.
6. Measure when performance is a real requirement.
7. Choose the simplest approach meeting the actual constraints.
8. Capture a non-obvious algorithmic decision if future maintainers would otherwise undo it.

## Waterfall / gated delivery

Use only when the project explicitly needs staged, approval-driven delivery rather than iterative development.

Typical gates:

- Requirements accepted.
- Architecture/design accepted.
- Implementation complete.
- Verification/QA complete.
- Release readiness accepted.
- Deployment/release complete.

Do not impose waterfall on a project that is already using an effective iterative process.

## Update-system recommendations

Use when designing application self-update/version-check behavior.

- Separate version discovery from package download/install.
- Use trusted release metadata and transport.
- Verify integrity/signatures when the platform supports it.
- Preserve rollback/recovery.
- Respect platform/store update rules.
- Avoid silent destructive migrations.
- Make update state observable and testable.

When the user approves an updater, implement it with the bundled [shadow-release-updater](../skills/shadow-release-updater/SKILL.md) sub-skill: signed manifest, code-free release repo, and per-platform clients.

## Workspace-specific delivery

Adapt delivery to the domain rather than using a single universal “done” checklist.

Examples of domain-specific evidence:

- Library: tests, package build, public API compatibility.
- Web app: build, key route smoke tests, accessibility/security checks.
- API: contract tests, auth allow/deny, migration checks.
- Mobile/desktop: build/install/launch, upgrade path, platform permissions.
- Game/VR: target build, scene/runtime smoke test, performance/device constraints.
- AI/RAG: eval set, retrieval/tool boundaries, cost/latency checks, data privacy.

## Multi-agent coordination

Use when multiple agents/models work in parallel.

- Give each agent a non-overlapping responsibility and explicit deliverable.
- Share stable project context and accepted decisions, not entire chat histories.
- Define ownership of files/modules to reduce conflicting edits.
- Require each agent to report evidence and unresolved assumptions.
- Merge through one coordination point that checks conflicts, tests, and architectural consistency.
- Do not treat agreement between multiple models as verification.
