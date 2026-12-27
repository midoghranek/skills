# screen-craft examples

Each example is a real run of the skill. A separate agent got the skill, the "before" file and one sentence on who uses the screen. The data is the same on both sides.

- The "before" screens were written for this page, on purpose, in the usual generic AI style.
- All products, places, people and numbers are invented.
- Claude Opus made the results, except the tide crossing, which Claude Fable made.

| Example | Kind of screen | One thing | Signature |
| :- | :- | :- | :- |
| [Tide crossing](#tide-crossing) | Glance, phone, day and night | Time until the road floods or opens | The sea against the road, in a rendered scene |
| [Night sky](#night-sky) | Glance, phone, dark | The best hours to look up | Tonight's sky, with Jupiter and Orion in place |
| [Greenhouse](#greenhouse) | Glance, desktop, Arabic RTL | The one house that needs water | A cutaway of the farm, wet soil drawn to its percentage |
| [Waiting room](#waiting-room) | Glance, phone, Arabic RTL | People ahead of you | The queue as numbered chairs beside the lit door |
| [Parking](#parking-the-four-stages) | Task, phone | When the parking ends | A parking meter that holds the controls |
| [Leak sensor settings](#leak-sensor-settings) | Settings, phone | The alarm that matters most | None, on purpose |
| [Returns desk](#returns-desk) | All-day work, desktop | Where the last book goes | Call numbers set like spine labels |

## Tide crossing

A road to an island that the sea covers twice a day. People check it before they drive.

![Two phones side by side. By day the road curves to an island with a lighthouse and the screen says 1 h 24 min until it floods. At night the same road is under moonlit water and the screen says 2 h 30 min until it opens.](tide-crossing/day-night.webp)

- **What changed:** eight equal cards became one answer. The road is dry or under water, in the picture as in the numbers.
- **Removed:** the greeting, slogan and emoji, and a progress bar that matched no number.
- **How it was made:** both pictures are one Blender scene from one camera ([scene.py](tide-crossing/scene.py), then [post.py](tide-crossing/post.py)). All text is HTML over it ([day](tide-crossing/day.html), [night](tide-crossing/night.html)).
- **Limits:** only two water levels exist. A real product needs a picture for each level or a live 3D view.

## Night sky

Is tonight worth going out for, and when?

![Before: a dark dashboard of equal cards with emoji. After: a starry sky with Orion and Jupiter marked, a telescope beside a red lantern, and 22:40 to 01:15 as the largest text.](night-sky/before-after.webp)

- **What changed:** the hours come first, and the sky shows where to look. The accent is the red of the lantern, which is easier on eyes that are used to the dark.
- **How it was made:** the stars are drawn with numpy and the ground is rendered in Blender ([scene.py](night-sky/scene.py)). Star positions are approximate, not checked against a catalogue.
- **Limits:** a cloudy or moonlit night needs its own picture.

## Greenhouse

A farm manager checks a few times a day whether any house needs water.

![Before: a dashboard of equal cards with emoji and gradient buttons, in Arabic. After: six greenhouses in cross-section with crops, roots and wet soil at different depths. House 3 is dry, and 31% is the largest text beside a blue button that opens its valve.](greenhouse/before-after.webp)

- **What changed:** the problem and its action are read first. The other five houses stay visible as proof that they are fine.
- **How it was made:** SVG in one HTML file ([after.html](greenhouse/after.html)).
- **Limits:** drawn for six houses at 1200x760.

## Waiting room

What a patient sees on their phone while waiting at a clinic.

![Before: a purple header and six equal cards with emoji, in Arabic. After: a waiting room with a large 3 on the wall, three white chairs numbered 21 to 23, a yellow chair 24, and a lit door with 20 inside.](waiting-room/before-after.webp)

- **What changed:** "3 ahead of you" is painted on the wall, and the chairs show the same queue.
- **Assumption:** chairs 21, 22 and 23 are worked out from 20 inside, 24 yours and 3 ahead.
- **Limits:** the chairs are drawn for a queue of three.

## Parking, the four stages

Choose how long to park, then pay. For this run the agent saved its work after each stage.

![Four phones: the generic before, the plain layout after stage 2, the same layout with a parking meter after stage 3, and the audited result.](parking/stages.webp)

1. **Purpose.** A driver at the kerb, phone in one hand, for under a minute. The one thing is when the parking ends, 15:40, because that is what they compare with their plans.
2. **Fundamentals.** Order, sizes, spacing and one accent. The screen already works here. ([stage-2.html](parking/stage-2.html))
3. **Signature.** A parking meter with 12 cells of 15 minutes, up to the 3 hour limit. It holds the - and + buttons. ([stage-3.html](parking/stage-3.html))
4. **Audit.** Six fixes. Among them: the needle ran into the digits at 3 hours, unused cells had a contrast of 1.28:1, and the reminder switch was too small to tap. ([after.html](parking/after.html))

## Leak sensor settings

People open it once in a while to change one thing.

![Before: seven equal cards with emoji and gradient switches. After: a plain list with the leak alarm large on a dark panel at the top.](settings/before-after.webp)

- **What changed:** order, grouping and type. The skill skips the signature on settings screens.
- **Reported, not changed:** "Always on" sits beside a switch that can turn it off.

## Returns desk

Library staff keep it open all day beside a barcode scanner. This one was made with an earlier version of the skill.

| Before | After |
| :-: | :-: |
| <img src="returns-desk/before.webp" width="420" alt="Before: greeting banner, four number cards with emoji, and a list with colored pills"> | <img src="returns-desk/after.webp" width="420" alt="After: scan field on top, then a large panel saying where the last book goes, then a plain list"> |

On work screens the skill asks for a quiet signature, so staff can read the same places all day.

## What the skill adds, and what it does not

We also asked the same model for two of these screens with the same data, but without the skill and without the "before" file. It did well:

| Greenhouse, without the skill | Parking, without the skill |
| :-: | :-: |
| <img src="greenhouse/without-skill.webp" width="520" alt="A tidy green dashboard with the dry house in a large panel and equal cards below"> | <img src="parking/without-skill.webp" width="220" alt="A parking screen with a car on a time ruler and 15:40 as the largest text"> |

A strong model can design a good new screen from a plain request. We expect the skill to help most with redesigning a generic screen that already exists, keeping every fact while doing it, deciding when a screen should stay quiet, and the audit at the end. We have not measured it with weaker models.

## How the skill was improved

Claude Fable reviewed the skill after the first trials. It judged the results correct but timid. The same waiting room shows the difference:

![Three phones: the generic before, a flat first version, and the fuller reviewed version.](waiting-room/skill-review.webp)

- On glance screens the skill now asks for the richest idea that can be built well. The old text stopped at the first one that worked.
- The palette comes from the subject, and the main action is filled.
- Drawn objects need a light direction, tones and a shadow.
- The audit has a list of signs that a result is too timid.
- There is new help for rendered scenes, and a script that checks contrast on a picture.

This is one run of each version, so chance plays a part.

## Not tested

- A real browser or phone. The pictures come from a static HTML renderer.
- A design made with Codex. The skill was only installed and found there.
- Small wording edits made after most of these runs.
- 200% text, screen readers, and most loading, error and empty states.
