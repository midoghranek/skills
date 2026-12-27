# Fundamentals: values

Starting points. An existing design system wins over these numbers; the relationships matter more than the values.

## Type scale

Four roles are enough for one screen:

| Role | Phone | Desktop | Notes |
| :- | :- | :- | :- |
| Key value | 56-80 | 64-96 | Glance screens. One or two characters can go to 128. On task screens 32-40, on workbenches 24-40. Go up to double when it stands beside a drawn signature or is read from a distance |
| Heading | 24-28 | 24-32 | |
| Body | 16-17 | 14-16 | Inputs stay at 16 or more on phones, or iOS zooms in |
| Detail | 13-14 | 12-13 | Never below 12 |

- Neighboring roles differ by at least 1.2x. The key value is at least 2x the next size on glance screens.
- Prefer weight or color over a fifth size. Lettering inside the signature and a unit beside its value do not count as sizes.
- Units: about 40-50% of the value's size, lighter color, same baseline.
- Numbers that change or line up in columns: `font-variant-numeric: tabular-nums`.
- Line height: 1.0-1.1 for the key value, 1.2-1.3 for headings, 1.5 for body.

## Space

- Scale: 4, 8, 16, 24, 32, 48, 64. Use 12 only inside dense controls.
- Screen edge: 16-24 on phones, 24-48 on desktop. Everything aligns to it.
- Inside a group 4-8, between related groups 16-24, between sections 32-48.
- Keep content clear of the status bar, notch and home indicator (`env(safe-area-inset-*)`).
- Nested radius: inner = outer - padding, so corners stay parallel.

## Color

- Neutrals do about 90% of the work. Tint them slightly toward the accent instead of using pure gray.
- The primary action is filled with the accent. Secondary actions are outlined or plain text. An outlined primary action reads as optional. Switches and the data inside a signature take the ink color or a state color, not the accent.
- Status needs a word or an icon too, never color alone.
- Dark mode is its own design: lift surfaces with lightness, not shadow; lower the accent's saturation; no pure white text on pure black.

## Layout by use

- **Glance:** the key value sits in the top half. One primary action at most, within thumb reach.
- **Task:** one column, one primary button. Keep the current step and the next action visible together.
- **Workbench:** density is a feature. Rows 36-44 high, keyboard paths, fixed positions so muscle memory works. The most repeated action is the cheapest to reach.

## Minimums

- Text contrast 4.5:1; 3:1 for text from 24px, or 18.7px bold, and for control borders and meaningful graphics. Measure with `scripts/contrast.mjs`, or over a picture with `scripts/image.mjs contrast`.
- Touch targets: 44x44 pt on iOS, 48x48 dp on Android, 24x24 CSS px as the web floor.
- Layout survives 200% text and 320px width with no sideways scroll.
