# Repository Refactor Protocol

Use for file/folder restructuring, module moves, cleanup after prototyping, or migration from a flat repository to a maintainable layout.

## Definition of done

A structural refactor is not complete when files have moved. It is complete when the project can still be imported, built, tested, and run from the new locations.

Preserve or deliberately migrate:

- Runtime entrypoints.
- Imports/module resolution.
- Test discovery.
- Build/package configuration.
- Asset/template paths.
- CLI/script/deployment commands.
- Documentation links.
- Public APIs unless a breaking change is approved.

## Preflight inventory

Before moving files, identify start/run/test/build/deploy commands, source/test/config/script/doc/asset groups, relative/aliased imports, fixtures, CI/Docker/package exports, and generated/private files that must remain untracked.

## Iterative move loop

1. Select one coherent file group.
2. Find all current references.
3. Move with history-preserving tools when appropriate and authorized.
4. Update imports, aliases, configs, tests, scripts, docs, and assets.
5. Add a temporary compatibility shim only if real callers need the old path (give shims a planned removal condition).
6. Run targeted and broader checks.
7. Search for stale path or module references before continuing.

## Wide-refactor exception (expand-contract)

When a mechanical rename or type change spans the whole codebase and cannot stay green per vertical slice:

1. **Expand**: introduce the new form alongside the old so existing callers remain green.
2. **Migrate in batches**: convert call sites per package or directory while keeping CI green batch to batch.
3. **Contract**: remove the legacy form once zero callers remain.

## Agent/tool adapter policy

- Prefer the canonical `SKILL.md` bundle in skills-compatible environments.
- Keep tool-specific adapters (`CLAUDE.md`, `CODEX.md`, `GEMINI.md`, `CURSOR.md`, `COPILOT.md`) short and limited to startup behavior.
- Never copy vendor system prompts, proprietary tool schemas, or prompt dumps into project docs.
- Keep local AI operating files out of public history via `.git/info/exclude` or ignored private files when appropriate.
