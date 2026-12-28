---
name: progress-tracker
description: Live progress page for one task — overall % plus a checklist and % bar per workstream, and a wall of cartoon characters showing which agent does what, in one fixed design. Use at the start of any multi-step task (about 4+ steps, long-running work, or work with subagents), update it at milestones, and delete it when the task is done. Also use when the user asks for a checklist, progress bar, or progress percentage.
---

# Progress tracker

Every multi-step task gets **its own** private progress page. It lives only as long as the task: it is created at the start, updated at milestones, and cleaned up at the end.

A subagent working inside a larger task reports to the parent's tracker instead of making its own, unless the parent asked for one.

## 1. Create (start of the task)

If you are resuming a task, look in its working notes for a tracker first and continue that one. If the local copy is gone, take the page back from the published version.

1. Copy `template.html` (next to this file) to `progress-<task-slug>/index.html` in the session scratchpad, or in a temporary folder outside the repository. Never edit the template itself, and never reuse another task's tracker.
2. Edit **only** the JSON in `<script id="data">`. Keep the styles and script unchanged so every tracker looks the same. In the JSON, write `</` as `<\/`.
   - `title`: the task name, e.g. "Checkout migration".
   - `updated`: the user's local time as HH:MM.
   - `note` (optional): how the % is estimated, and the time left if the user asked for it (say what it leaves out).
   - `agents` (optional): the number of subagents running. It must match the `team` entries that work, without the main session.
   - `look` (optional): `"blue"` gives blue, lime and ink. Leave it out for the usual green. Keep one look per project.
   - `team` (optional): the cartoon wall, one hanging price-tag character per agent. **Fill it whenever a task uses agents**, the main session included. One entry each:
     - `n`: name, e.g. "Reviewer". `m`: the exact model and where it runs, or "not started yet".
     - `r`: role, which picks the hat and tool: `lead`, `director`, `engineer`, `reviewer`, `writer`, `tester` or `helper`.
     - `st`: `work` (swings), `wait` (up next), `rest` (asleep) or `done`.
     - `job`: exactly what it is doing now, in under 12 words. Keep it true: change it when an agent starts, finishes or hits a limit.
     - `done` (optional): jobs counted in the task's log, drawn as a small bar. Leave it out if you have not counted.
   - `ws`: one entry per workstream:
     - `n`: name.
     - `w`: weight, by expected effort. The weights must add up to 100.
     - `pct`: that workstream's progress.
     - `s`: one-line status.
     - `items`: a list of `[state, text]`. State is `"d"` done, `"p"` in progress, or `""` to do.
3. Show it:
   - **With a tool that publishes pages** (such as Claude artifacts): publish it as a new private page titled "<task> progress", with a checklist icon. If the tool has a guide for pages, read it first.
   - **Without one** (Codex or a plain terminal): keep the local file and give the user its full path to open in a browser. They refresh to see changes. Do not upload it anywhere else.
4. Give the user the link or path once. Write it in your working notes, with the page's id and version if it has them.

## 2. Update (at milestones)

Update after a commit, an agent that starts or finishes, a build, a test run, a blocker or a user decision. Don't run a per-minute timer unless the user asks for one: it costs tokens and mostly finds nothing.

1. Edit the JSON with a small node or sed script. Keep any script you write in the tracker's own folder.
2. Refresh `updated`.
3. Republish to the same page, based on the version from your last publish. A local file only needs saving.

Before a long step, say in `s` what is running and when it started: the page cannot change while the step blocks you.

If the user wants it closer to live, refresh after every change instead, and never leave the page more than a minute behind while you are not blocked.

If the session has to end before the task does, publish once more: put where it stopped and the next step in `s`, set `agents` to 0 and working agents to `rest`. Write the same next step in your working notes, and leave the page up for the session that resumes.

Honesty rules:
- Mark an item `"d"` only after it is verified: tests ran, the build was checked, or it was checked on a device.
- Never show a gate, threshold or held item as done before it is met.
- Put blockers in `s`, e.g. "Paused: disk full".
- If a step is split into more items, lower `pct` rather than overstate progress.
- `pct` for a workstream ≈ done items / total items, adjusted for item size.

## 3. Clean up (when the task is done)

1. Set every workstream to 100%, every agent to `done` and `agents` to 0, and publish one final update, so the end state is visible. Take out an agent that never ran.
2. In your final message, give the user the outcome summary. The summary is the lasting record; the tracker is not.
3. Delete the published page. If the user has to confirm and declines, leave it.
4. Delete the local `progress-<task-slug>/` folder, and nothing else. If the local file is the only copy, leave it until the user has seen the end state, and write in your working notes that it is still to be deleted.
5. Stop any timer you created for the tracker.
6. If the task is abandoned or cancelled, clean up the same way, but leave the percentages as they are.
