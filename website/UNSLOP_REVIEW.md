# Unslop review

Checklist: unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: desktop home, tablet at 200% text, phone at 250% text (3 of the 3 allowed).

## Direction
- Product: a study page that checks whether a country-aware CLIP prompt needs the image's own country.
- Character: exact, domestic, a little dry.
- World: Dollar Street household photos and passport stamps. Violet stamp ink is the one accent.

## Audit by group
- Surfaces and color: no gradients, glows, blobs or glass. One warm neutral ramp and one accent, used on the own-country stamp, the own-country dot and links. Nothing found.
- Type: headings at weight 400 to 500, no uppercase tracked labels, figures in Menlo with tabular numbers. Nothing found.
- Icons: none used, no emoji. Nothing found.
- Spacing: steps of 4, 8, 12, 16 and 24 px, card padding one value. Nothing found.
- Copy: no greetings, exclamation marks or hype; buttons without trailing periods. One fix: the status line read only "Saved results loaded"; it now says how many images are on the bench.
- Components: one chart with one highlight color and one open marker; no badges or pills. Nothing found.
- Hero: an asymmetric split of the question and finding beside one saved image, one action. Nothing found.
- Motion: only the user-started step-through. Nothing found.

## Fixes made after the screenshots
- The first chart was an SVG whose labels stayed small at 200% and 250% text. Replaced it with an HTML dot chart whose labels and values scale with the text and wrap on narrow screens.
- Phone at 250% text: page padding and card padding moved to fixed pixels so headings are not squeezed, the filter selects take the full width, and long method names and image ids wrap.

## Not checked
- The phone 250% screenshot is a very tall image (about 30,000 px) and could only be read at a reduced scale; its readability rests on the QA checks for overflow and squeezed text, which both pass.
