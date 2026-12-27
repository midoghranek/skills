# Skills

General skills for AI coding agents, usable in any project. The same files work in Claude Code and in Codex.

Skills are grouped by field. Each field is a plugin, so you install only the ones you need.

| Plugin | Skill | What it does |
| :- | :- | :- |
| `ui-design` | [`screen-craft`](plugins/ui-design/skills/screen-craft/SKILL.md) | Designs or redesigns one screen in four stages: purpose, fundamentals, one signature element, audit |

## Install

### Claude Code

```
claude plugin marketplace add midoghranek/skills
claude plugin install ui-design@midoghranek-skills
```

Then, in a session: `/ui-design:screen-craft` followed by the screen you want. Claude can also pick the skill by itself when the request fits.

### Codex

```
codex plugin marketplace add midoghranek/skills
codex plugin add ui-design@midoghranek-skills
```

Then type `$` in a session and choose `ui-design:screen-craft`. Call it by name: recent Codex versions leave skill descriptions out of the starting list, so it is less likely to pick the skill by itself.

### One skill, without the plugin

Copy the skill's folder (the one that holds `SKILL.md`) to:

| | All your projects | One project |
| :- | :- | :- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |

## Update

```
claude plugin marketplace update midoghranek-skills
claude plugin update ui-design@midoghranek-skills
codex plugin marketplace upgrade midoghranek-skills
```

There is no version number on purpose: every pushed commit counts as a new version.

## Example

`screen-craft` applied to a sample waiting-room screen. Both pictures hold the same booking.

| Before | After |
| :-: | :-: |
| <img src="docs/examples/screen-craft/waiting-room/before.png" width="300" alt="Before: purple gradient, greeting, and six equal cards with emoji"> | <img src="docs/examples/screen-craft/waiting-room/after.png" width="300" alt="After: a large 3 for people ahead, and the queue drawn as numbered seats beside the room door"> |

A second sample, an all-day work screen, and what was not tested: [docs/examples/screen-craft](docs/examples/screen-craft/README.md).

## Add a skill

1. Pick a field under `plugins/`, or add one: a folder with `.claude-plugin/plugin.json`, and an entry in `.claude-plugin/marketplace.json` with the same name.
2. Create `plugins/<field>/skills/<skill-name>/SKILL.md`. It needs `name` and `description` at the top. The description says what the skill does and when to use it, most important words first.
3. Keep `SKILL.md` short. Put detail in `references/`, and say in `SKILL.md` when to open each file. Put anything a script can check in `scripts/`.
4. Keep it general: no product names, no private data, no paths from one machine.
5. Try it on a real case, fix what was unclear, and note what you did not test.
6. Run `claude plugin validate .` and `claude plugin validate plugins/<field>`, then add the skill to the table above.

## License

[MIT](LICENSE)
