# AGENTS.md

Public marketplace of AI artifacts (plugins, skills, commands, agents, MCP configs)
for the Mobitru platform. Primary target: Claude Code. Codex and other agents that
follow the Agent Skills format (`SKILL.md`) are supported or planned.

## Layout

```
.claude-plugin/marketplace.json   Claude Code marketplace catalog (source of truth for listing)
plugins/<plugin-name>/            One directory per plugin
  .claude-plugin/plugin.json      Claude plugin manifest (name, description, version)
  .codex-plugin/plugin.json       (future) Codex manifest; same plugin dir, no duplication
  skills/<skill-name>/SKILL.md    Agent Skills — shared by every agent
  commands/ agents/ hooks/        Claude-specific components (optional)
  .mcp.json                       MCP server config (optional)
  README.md
templates/plugin/                 Copy this to start a new plugin
scripts/validate.py               Validates marketplace + plugins (run in CI)
```

## Rules

- **Skills are agent-neutral.** Put all reusable behavior in `skills/<name>/SKILL.md`
  (frontmatter: `name`, `description`). Don't reference Claude-only tools in a skill
  unless the plugin is explicitly Claude-only. Agent-specific wrappers live beside
  skills, never inside them.
- `name` in SKILL.md must equal its directory name; kebab-case; plugin names prefixed
  `mobitru-` unless they are generic.
- Every plugin must be listed in `.claude-plugin/marketplace.json` with a relative
  `source` (`./plugins/<name>`) and its `plugin.json` must have a `version`; bump the
  version on any change users should receive.
- **This repo is public.** Never commit secrets, tokens, internal hostnames/URLs,
  customer data, or EPAM-internal documents. Use placeholders (`<MOBITRU_TOKEN>`).
- Keep SKILL.md concise; put long material in `references/` files loaded on demand.

## Workflow

1. `cp -r templates/plugin plugins/<name>` and edit manifest, skills, README.
2. Add the entry to `.claude-plugin/marketplace.json`.
3. `python3 scripts/validate.py` must pass.
4. Test locally: `/plugin marketplace add ./` then `/plugin install <name>@mobitru-ai-hub`.
