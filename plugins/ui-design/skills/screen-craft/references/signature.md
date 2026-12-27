# Finding one signature

The signature is what people would describe to a friend. It has to come from this subject, so it cannot be picked from a list of effects.

## Find it

Answer these in one line each, then choose:

1. What shape does the data have? A countdown, a queue, a level, a route, a balance between two sides, a cycle, a stack.
2. What does the subject look like while it is happening? Name real objects, materials, light, places.
3. What changes during use, and what would that change look like?

Prefer an answer where 1 and 2 meet: the data drawn as the thing it is about. A picture placed behind unrelated numbers is wallpaper.

## Test it

Keep it only if all are true:

- **Swap:** it would look wrong in a product about something else. Fitting a close neighbor is fine: a drawn queue suits a clinic and a bank, but not a bank balance.
- **Data:** remove it and the user loses information, not only mood.
- **Speed:** the one thing is still read first and at least as fast.
- **Range:** it holds up at zero, at maximum, with missing data and with the longest text.
- **Buildable:** you can make it well with what you have.

On "buildable", be honest. Type, geometry, charts, maps and simple shapes can be drawn in code. Realistic scenes, people, animals and products usually cannot: they need a photo, a 3D render or an illustrator. Do not ship a crude vector drawing of them. Choose a simpler signature, or name the asset that is needed and leave a clean slot for it.

## Build it

- Everything around it goes quieter. Loud signature, plain interface.
- **Scene:** keep a calm area where text sits, or put a gradient scrim under the text. Check contrast on the busiest pixel behind it, not the average.
- **Glass:** only over something worth seeing through. One layer, never glass on glass. Give it a solid fallback for `prefers-reduced-transparency` and for browsers without `backdrop-filter`.
- **Light:** one source and one direction. Highlights and shadows agree with it. Tint nearby surfaces from the scene's own colors.
- **Motion:** only to show a change in the data. 150-300ms for interface changes. Provide a still version for `prefers-reduced-motion`.
- **Day and night** versions are worth it only when the subject has them.

## When to skip

Skip it for settings, forms, legal text, dense tables, errors, and emergencies. Clear type, exact alignment and good wording are character enough.
