# Nexus-APCP Source Map

Source repository: <https://github.com/AybarsBarut/Nexus-APCP>

This Agent Skill consolidates the Nexus-APCP protocol kit and its integrated workflow domains into progressive-disclosure modules under `references/`.

| Repository Source / Domain | Skill Destination |
| --- | --- |
| `AGENTS.md`, `rules/AI_MAIN.md`, `rules/CONTEXT_OPTIMIZATION.md`, `rules/PONYTAIL_*` | `SKILL.md` & [core-execution.md](core-execution.md) |
| `AI_PROJECT_CONTEXT_PROTOCOL.md`, `TASK_PROGRESS.yaml`, `rules/DECISION_LOG_PROTOCOL.md` | [context-state.md](context-state.md) & `assets/` |
| `rules/AI_AGENT_SKILLS_PROTOCOL.md`, `rules/CODEGRAPH_INTEGRATION_PROTOCOL.md` | [engineering-workflows.md](engineering-workflows.md) |
| `rules/MACP_IMPLEMENTATION_GUIDE.md` (modern subagent & model-bridge synthesis) | [orchestration.md](orchestration.md) |
| `templates/UNIVERSAL_APPLICATION_SECURITY_PROTOCOL.md`, `templates/WEBSITE_BACKEND_SECURITY_OPTIMIZATION_PROTOCOL.md`, `rules/DOMAIN_SPECIFIC_GITIGNORE_PROTOCOLS.md` | [security-audit.md](security-audit.md) |
| Defensive reverse-engineering & authorized security routing | [security-reverse-routing.md](security-reverse-routing.md) |
| `templates/FRONTEND_APPLICATION_DESIGN_PROTOCOL.md` (anti-slop, 5-lens audit, monochrome profile) | [design-systems.md](design-systems.md) |
| `docs/SEO_CHECKLIST.md`, `llms.txt`, `scripts/validate_translation.py` | [prose-seo-localization.md](prose-seo-localization.md) |
| `templates/GAME_UNITY_ENGINEERING_PROTOCOL.md` | [gamedev-unity.md](gamedev-unity.md) |
| `rules/FILE_STRUCTURE_REFACTOR_PROTOCOL.md`, `rules/AI_TOOL_ADAPTER_COMPATIBILITY_PROTOCOL.md` | [repository-refactor.md](repository-refactor.md) |
| `templates/DEBLOAT_APPLICATION_GUIDE.md`, `templates/DISCOVER_ALGORITHM_DESIGN_GUIDE.md`, `templates/WATERFALL_DEVELOPMENT_PROTOCOL.md`, `rules/UPDATE_SYSTEM_RECOMMENDATION_PROTOCOL.md`, `rules/WORKSPACE_SPECIFIC_DELIVERY_PROTOCOLS.md` | [product-protocols.md](product-protocols.md) |
| `templates/AI_ASSISTANT_PROMPT_TEMPLATES.md` | [templates.md](templates.md) |
| `skills/shadow-release-updater/` (signed release and auto-update sub-skill) | [shadow-release-updater/SKILL.md](../skills/shadow-release-updater/SKILL.md) |

## Conversion Principles

- Progressive disclosure: load only the reference matched to the active task.
- One canonical entrypoint (`SKILL.md`) instead of duplicating full protocols into tool adapters.
- Project-specific context stays local to target repositories rather than baked into this reusable skill.
- Strict zero-emoji, zero-personal-attribution, and defensive-only security boundaries.
