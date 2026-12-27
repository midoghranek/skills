# Scenes from a renderer, an image tool or a photo

Read this only when the signature is a realistic picture. The scene must still pass every test in [signature.md](signature.md).

## Plan before you render

- Fix the text zones first: where the key value, the details and the action sit. Then compose the picture around them. Keep the horizon, light sources and busy detail out of those zones.
- Use one camera and one framing for every state, so the layout does not move when the data changes. Change only the light, the weather and the state of the subject.
- The picture must carry data. Either draw the changing part in code over the picture (a level marker, a position), or make one picture for each state the data can reach.
- If you draw over the picture, export the pixel positions of the landmarks you need from the scene and place the marks from those positions. Do not place them by eye.
- Decide what shows for zero, maximum and missing data. A picture must never contradict the numbers, for example a dry road while the text says it is flooded. If no picture fits a state, show a plain background and the numbers.

## Check the picture

Look at it at full size before you place text. Rendered and generated pictures often have these faults:

- Objects with no shadow where they touch the ground, or at the wrong scale
- Lights, shadows and reflections that disagree with each other
- A tilted horizon, bent straight lines or repeated texture
- Unreadable lettering or signs. Remove all lettering from the picture; text belongs to the interface.

Render again or choose another picture. Do not hide a fault behind a panel.

## Text over the picture

- Grade the picture itself first: darken or lighten it under the text zones, the way a photographer darkens a sky. Add a gradient under the text only if that is not enough, and shape it so it does not cover a light source or the subject.
- Measure contrast on the picture, not from color values: render the screen with its text hidden, then run `node scripts/image.mjs contrast shot.png <x> <y> <w> <h> <text color>` for each text block.
- The accent over a full scene is usually white, or one color that appears nowhere else at that strength; a light in the scene can supply it. The primary action is the only solid, filled control.
- For a glass panel, a blurred and darkened crop of the same picture, used as the panel's background, looks the same in every browser and costs less than `backdrop-filter`. It also serves as the reduced-transparency fallback.

## Weight

- Size the picture for the screen and compress it, to about 400 KB or less on a phone.
- Reserve its space and show a solid color taken from the picture while it loads. The key value is real text and paints first.
