# Mobitru AI Hub

Public marketplace of AI plugins and skills for [Mobitru](https://mobitru.com).

## Install (Claude Code)

```
/plugin marketplace add Mobitru/mobitru-ai-hub
/plugin install <plugin-name>@mobitru-ai-hub
```

## Available plugins

| Plugin | Description |
|--------|-------------|
| [mobitru-mobile-cli](plugins/mobitru-mobile-cli) | Automate mobile testing on Mobitru cloud real Android and iOS devices via `mobitru-mobile-cli` |
| [mobitru-playwright-cli](plugins/mobitru-playwright-cli) | Automate web browser testing on Mobitru cloud Chromium, Firefox, and WebKit via `mobitru-playwright-cli` |

## Other agents

Skills in `plugins/*/skills/` follow the Agent Skills format (`SKILL.md`) and can be
used by Codex and other compatible agents; Codex packaging is planned.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md).
