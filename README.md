# Skills

General skills for AI coding agents, usable in any project. The same files work in Claude Code and in Codex.

## screen-craft

It takes a generic screen and gives it a clear priority and a character of its own. The data stays the same.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/examples/screen-craft/tide-crossing/day-night.webp">
  <img src="docs/examples/screen-craft/tide-crossing/loop.webp" width="1000" alt="Animation: a generic purple app screen with equal cards is wiped away. Behind it is the same app as a sunlit road to an island with a lighthouse. Night falls, the sea covers the road and the lighthouse beam moves.">
</picture>

A tide crossing app. The sea stands where the data says it stands. [Sharper video](docs/examples/screen-craft/tide-crossing/loop.mp4)

| | |
| :-: | :-: |
| <img src="docs/examples/screen-craft/night-sky/before-after.webp" width="480" alt="Before: a dark dashboard of equal cards. After: a starry sky with Orion and Jupiter marked, and the best hours as the largest text."> | <img src="docs/examples/screen-craft/waiting-room/before-after.webp" width="480" alt="Before: six equal cards in Arabic. After: a waiting room where numbered chairs show the queue."> |
| **Night sky.** Six cards became the sky itself, with the best hours first. | **Waiting room.** The queue became chairs, and "3 ahead" is on the wall. |
| <img src="docs/examples/screen-craft/parking/before-after.webp" width="480" alt="Before: cards with emoji. After: a parking meter showing that parking ends at 15:40."> | <img src="docs/examples/screen-craft/settings/before-after.webp" width="480" alt="Before: seven equal cards with switches. After: a plain grouped list with the leak alarm on top."> |
| **Parking.** The end time leads, on a meter that you adjust. | **Settings.** No illustration here, only order and type. |

**Greenhouse.** House 3 is dry. You see it, and the button that fixes it, before anything else.

<img src="docs/examples/screen-craft/greenhouse/before-after.webp" width="1000" alt="Before: an Arabic dashboard of equal cards. After: six greenhouses in cross-section with wet soil drawn to its percentage. House 3 is dry at 31% beside a button that opens its valve.">

The "before" screens were written for this page in the usual generic style. [All examples](docs/examples/screen-craft/README.md) shows one stage by stage, how each was made, and what was not tested.

## progress-tracker

It gives one long task a live page of its own: how far it is, what is left, and which agent is doing what right now.

<img src="docs/examples/progress-tracker/checkout.webp" width="1000" alt="A progress page titled Checkout migration at 65%. Five cartoon price tags hang from a rail, one for each agent, with its model, its state and its current job. Below, each workstream has a percentage bar and a checklist.">

An invented task, made with the skill's own template. [The page's source](docs/examples/progress-tracker/checkout.html)

- **Starts** by itself on a task of about four steps or more, or when you ask for a checklist, a progress bar or a percentage.
- **Updates** at milestones, not on a timer, so it costs few tokens. Ask for closer to live if you want it.
- **Stays honest:** an item is ticked only after its tests ran or its build was checked, and a blocker is written on the page.
- **Survives a new session:** the page and the notes say where the work stopped and what comes next.
- **Cleans up:** when the task ends you get a summary, and the page is deleted.

In Claude it is a private artifact with a link. In Codex or a plain terminal it is a local HTML file that you open and refresh.

```
Use progress-tracker for this task: move checkout to the new payment form.
```

### Use it on every long task

Add this to your project's `CLAUDE.md` or `AGENTS.md`:

```
For any task with 4 or more steps, or that uses subagents, use the progress-tracker skill.
Update it at milestones, and mark an item done only after it is verified.
```

## What is inside

Skills are grouped by field. Each field is a plugin, so you install only the ones you need.

| Plugin | Skill | What it does |
| :- | :- | :- |
| `ui-design` | [`screen-craft`](plugins/ui-design/skills/screen-craft/SKILL.md) | Designs or redesigns one screen in four stages: purpose, fundamentals, one signature element, audit |
| `workflow` | [`progress-tracker`](plugins/workflow/skills/progress-tracker/SKILL.md) | Follows one long task on a live page: overall %, a checklist per workstream, and who is working on what |

## Install

### Claude Code

```
claude plugin marketplace add midoghranek/skills
claude plugin install ui-design@midoghranek-skills
claude plugin install workflow@midoghranek-skills
```

Then, in a session: `/ui-design:screen-craft` followed by the screen you want, or `/workflow:progress-tracker` followed by the task. Claude can also pick a skill by itself when the request fits.

### Codex

```
codex plugin marketplace add midoghranek/skills
codex plugin add ui-design@midoghranek-skills
codex plugin add workflow@midoghranek-skills
```

Then type `$` in a session and choose `ui-design:screen-craft` or `workflow:progress-tracker`. Call it by name: recent Codex versions leave skill descriptions out of the starting list, so it is less likely to pick the skill by itself.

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
claude plugin update workflow@midoghranek-skills
codex plugin marketplace upgrade midoghranek-skills
```

There is no version number on purpose: every pushed commit counts as a new version.

## Add a skill

1. Pick a field under `plugins/`, or add one: a folder with `.claude-plugin/plugin.json`, and an entry in `.claude-plugin/marketplace.json` with the same name.
2. Create `plugins/<field>/skills/<skill-name>/SKILL.md`. It needs `name` and `description` at the top. The description says what the skill does and when to use it, most important words first.
3. Keep `SKILL.md` short. Put detail in `references/`, and say in `SKILL.md` when to open each file. Put anything a script can check in `scripts/`.
4. Keep it general: no product names, no private data, no paths from one machine.
5. Try it on a real case, fix what was unclear, and note what you did not test.
6. Run `claude plugin validate .` and `claude plugin validate plugins/<field>`, then add the skill to the table above.

## License

[MIT](LICENSE)
