---
name: screen-craft
description: Design or redesign one app or web screen so it has clear priority, solid fundamentals and its own character instead of a generic AI look. Use when asked to design, restyle, polish or review a screen, page or dashboard, or when a UI looks generic, cluttered, templated or "AI-made". Works with any product, framework or language, including Arabic and RTL. Not for logos, illustrations or whole design systems.
---

# Screen craft

Take one screen through four stages, in order. Do not start with colors or effects: most of what makes a screen look generic is missing priority, not missing decoration.

Keep within the job:
- Work on the screen that was named. Do not restyle the rest of the product.
- When restyling, keep every fact, action and behavior: move or demote them, never drop, invent or reword them. Decoration, slogans and headings that only label decoration may go. List everything you removed.
- If the source contradicts itself (a bar at 75% that matches no number), do not carry the error over: show what the data supports and report it. Mark anything you worked out from other values as an assumption.
- Use the project's own tokens, components, fonts and icon set when they exist. Extend them before adding new ones.
- Produce one direction, not several, unless the user asks for options.
- Open a reference file only when its stage needs it.

## 1. Purpose

Before any code, read the existing screen or request and write this brief in five short lines:

1. **Moment:** who opens this, where, how often, and for how long.
2. **The one thing:** the single value or action they came for.
3. **Support:** at most three things that help them trust or act on it.
4. **Demoted:** everything else, and where it goes (lower, smaller, behind a tap).
5. **Use:** *glance* (seconds, to learn one thing), *task* (minutes, to finish something) or *workbench* (hours, repeated all day).

Take these from the product and its data. If two different "one things" are both plausible and they lead to different screens, ask one question. Otherwise choose, state the choice and go on.

## 2. Fundamentals

Settle order, sizes and grouping before any effect. Decide them in your plan; a separate neutral version is not needed.

- **Hierarchy:** the one thing is the largest or heaviest element and appears first. If everything is in an equal card, nothing has priority.
- **Space:** use one spacing scale (4, 8, 16, 24, 32, 48, 64). Space inside a group is smaller than space between groups.
- **Type:** at most four sizes, with a clear jump between them. Set units and labels smaller or lighter than the value.
- **Containers:** group with space first, then a divider, then a surface. No cards inside cards.
- **Color:** one accent means "act here", nothing else. States such as late or on hold get their own color plus a word. A scene may bring its own colors, but none may be mistaken for the accent or a state.
- **Danger:** cancel and delete stay findable but quiet, away from the main action. If nothing confirms them, recommend it.
- **Icons:** one family, one stroke weight. Never emoji as icons.

Exact values and platform minimums: [references/fundamentals.md](references/fundamentals.md).
Any Arabic, RTL or mixed-direction text: read [references/arabic-rtl.md](references/arabic-rtl.md) first.

## 3. One signature

Give the screen one memorable element that comes from its own subject and carries real data. One, not three.

Look for it in this order: the shape of the data itself, then an object or material from the subject's world, then a full scene. Stop at the first that works.

How loud it may be depends on the use from stage 1:

| Use | Signature |
| :- | :- |
| Glance | May own the screen, including a full-bleed scene |
| Task | One region. It must not delay or cover the action |
| Workbench | Quiet: a typographic or data detail. No scenes, glass or ambient motion |

Glass, glow, gradients and 3D are options for a scene that needs them, never defaults. If the subject offers nothing natural, skip this stage and let strong typography be the character. That is a good result.

How to find, test and build one: [references/signature.md](references/signature.md).

**Check, twice:**
1. *Name:* cover the product name. Someone can still tell what kind of thing this is, and the element would look wrong in a product about something else.
2. *Blur:* render, shrink the picture to about 40px wide, scale it back up and look. The one thing is still what you find first. If its look changes with the data, test the most common state too, not only the sample. A signature often wins this by accident; when it does, calm the signature or enlarge the one thing.

## 4. Audit

Render the screen and look at the picture; do not judge from code. Then go through [references/audit.md](references/audit.md): generic-look signs, states, accessibility, performance. Fix what fails and render again.

If you cannot render it, say so plainly and mark the visual checks as not done.

## Report

End with a few lines: the one thing you chose and why, the signature (or why there is none), what you demoted, removed or recommend removing, assumptions and errors found in the source, and what you did not test.
