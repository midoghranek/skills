# screen-craft trials

Both samples were made for these tests. Each `before.html` was written on purpose with the usual generic AI look. Each `after.html` was made by a separate agent that was given only the skill, the before file and one sentence on who uses the screen. People and data are invented.

## Waiting room: a glance screen

What a patient sees on their phone while waiting at a clinic. Egyptian Arabic, RTL, 390x844.

| Before | After |
| :-: | :-: |
| <img src="waiting-room/before.png" width="280" alt="Before: purple gradient, greeting, and six equal cards with emoji"> | <img src="waiting-room/after.png" width="280" alt="After: a large 3 for people ahead, and the queue drawn as numbered seats beside the room door"> |

- **The one thing:** how many people are ahead.
- **Signature:** the queue itself, drawn as numbered seats beside the lit door of the room.
- **Removed:** a slogan, and a progress bar at 75% that matched no number on the screen.
- **Assumption:** seats 21, 22 and 23 are worked out from 20 inside, 24 yours and 3 ahead.

## Returns desk: an all-day work screen

What library staff keep open beside a barcode scanner. English, 1200x760.

| Before | After |
| :-: | :-: |
| <img src="returns-desk/before.png" width="420" alt="Before: greeting banner, four number cards with emoji, and a list with colored pills"> | <img src="returns-desk/after.png" width="420" alt="After: scan field on top, then a large panel saying where the last book goes, then a plain list"> |

- **The one thing:** where the book just scanned goes.
- **Signature:** a quiet one, as the skill asks for on work screens: call numbers set like spine labels.
- **Removed:** the greeting, slogan, emoji, pills and the "Tools" heading.
- **Source gap:** the late book shows a fine but no destination. It was left as it is and reported.

## What the trials changed in the skill

- After the first: the blur check moved to after the signature, because the door first drew more attention than the number. Rules were added for contradictory data, derived values, cancel and delete, safe areas, and Arabic fonts with missing digits.
- After the second: state colors were separated from the accent, the blur check now covers the most common state, and the report lists assumptions and source errors.

## Not tested

- The small edits made after the second trial.
- A real browser or phone. The pictures come from a static HTML renderer.
- The same agent working without the skill, for comparison.
- A form or another step-by-step task screen.
- A design made with Codex. The skill was only installed and found there.
- 320px width, 200% text, screen readers, dark mode and most other states.
