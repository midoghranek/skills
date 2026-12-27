# Audit

Go through it against the rendered picture. Fix, render again, then report only what is left.

## Signs of a generic AI look

Each of these needs a reason from this product. Without one, decoration and slogans go, and facts and actions move or change form:

- Purple-blue gradient, or a gradient whose only job is decoration
- Emoji used as icons
- A greeting or slogan in the most valuable spot
- A grid of equal cards, each with an icon in a tinted square
- Every surface with the same radius, border and shadow
- A colored stripe down one side of a card
- Glass, glow or blobs with nothing behind them
- A badge or pill on everything
- Small uppercase, letter-spaced labels above every section
- Invented metrics, testimonials or filler copy
- A button that says "View details" when the details fit on the screen

Then the opposite failure: has the signature turned into decoration, or slowed the one thing down?

## Priority and layout

- [ ] The one thing is found first in the final render, blurred (stage 3)
- [ ] At most four type sizes; every gap is on the scale; edges line up
- [ ] Facts and actions from the original are all still reachable

## States

- [ ] Loading keeps the layout still; empty says what to do next; error says what happened and how to recover
- [ ] Zero, very large, negative and missing values; longest name; one item and many
- [ ] Offline or stale data is labeled with its time, if that can happen

For a mockup, build the most common state and list the rest as not built. For production code, build every state the screen can reach. With live data, at least describe two: stale, and finished (the count reached zero, it is your turn).

If the picture looks broken in a way the code does not explain (missing digits, collapsed columns), test a tiny file first: the renderer or font may be at fault, not the design.

## Accessibility

- [ ] Contrast measured: `node scripts/contrast.mjs <text> <background> ...`
- [ ] Meaning never depends on color alone
- [ ] Real buttons, links, headings and labels; visible focus; logical focus order
- [ ] A drawn signature has a text equivalent, or is hidden when the text already says it
- [ ] Targets are large enough; 200% text and 320px width hold
- [ ] Reduced motion and reduced transparency are respected

## Performance

- [ ] The one thing is real text and paints without waiting for the scene
- [ ] Images are sized, compressed and have reserved space
- [ ] At most one blurred layer over moving content; animate only `transform` and `opacity`
- [ ] No new library for one effect

## Direction and language

- [ ] If the product has an RTL or second language, that version was rendered too
