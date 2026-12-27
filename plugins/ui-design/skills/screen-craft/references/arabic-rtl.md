# Arabic and RTL

## Direction

- Set `dir="rtl"` and `lang="ar"` on the root. Use logical properties (`margin-inline-start`, `inset-inline-end`, `text-align: start`), never left/right.
- Mirror: layout order, back and forward arrows, progress, steps, sliders.
- Do not mirror: logos, media controls, clocks, checkmarks, charts with a numeric axis unless the product already does, phone numbers, code.
- Wrap user text, names, codes and numbers that sit inside other-direction text in `<bdi>` or `dir="auto"`. Test minus signs, ranges, percentages, times and phone numbers: these are what break.

## Type

- Pick a typeface drawn for Arabic with the weights you need. Do not rely on a Latin font's fallback, and never fake bold or italic.
- Arabic looks smaller than Latin at the same size: go up 1-2px on body and detail, and give it line height 1.6-1.8. Headings need 1.3-1.4 so marks and descenders are not cut.
- Never add letter-spacing: it breaks the joined letters. There are no capitals, so label styles that depend on uppercase need weight or color instead.
- Check that the font really has the digits and punctuation you use (٪ · . : ،). Missing ones fall back silently to another font, or break the line.
- When Arabic and Latin share a line, match them by eye on x-height and weight.

## Numbers

- Choose Arabic-Indic (٠١٢) or Western (012) digits from the audience and what the product already uses. Use one set across the whole screen.
- Format with the locale, for example `Intl.NumberFormat('ar-EG')`, and set the numbering system on purpose with `-u-nu-latn` or `-u-nu-arab`.
- Use tabular digits in columns and check that the font has them for the digit set you chose.
- Currency and units go where the locale puts them. Keep the value and its unit from splitting across lines.

## Words

- Arabic counts have singular, dual and several plural forms. Use `Intl.PluralRules('ar')` or the i18n library, not "count + noun".
- Write the copy in the audience's own register; do not translate word by word.
- Lengths differ from English in both directions. Test the longest real label in each language.
