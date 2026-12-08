# UI spec: right country or swapped country in CLIP prompts

## Audience and job
A vision researcher, or the paper's authors, who has two minutes. They should leave knowing what the paper showed, what we tested on top of it, that our result is inconclusive with its interval, and that they can open any of the 165 images where the two country prompts disagree.

## Direction
- Product: a small study page that checks whether the country named in a CLIP prompt has to be the image's own country.
- Character: exact, domestic, a little dry.
- World: Dollar Street household photos and the paperwork of countries. Ink stamps in a passport are the native mark for "which country", so the two country conditions are drawn as two stamps.
- Signature: paired country stamps. Each saved image shows its own country and the swapped country as two stamps, each over the class that prompt set predicted, with the true class between them.
- One bright element: the stamp pair on the evidence card. The chart and chrome stay neutral.

## Type pairing
Hoefler Text (fallback Georgia, serif) for headings at weight 400 to 500; Avenir Next (fallback system-ui) for text and controls; Menlo (fallback ui-monospace) with tabular figures for numbers, image ids and country tags. System stacks only, no font download.

## Palette with contrast
Paper neutrals tinted warm, one violet stamp ink.
- Light: page #f6f3ec, card #fffdf8, text #24211c, secondary #5c564b, hairline #d9d2c4, accent #6b4fa0, wrong mark #8f3a2a.
- Dark: page #1c1a17, card #26231f, text #ece7dc, secondary #b8b0a1, hairline #45403a, accent #bda8e6, wrong mark #e0957f.
Every pair is in palette.json and checked by `prt contrast` (text 4.5, large text 3, lines 3).

## Spacing
4px base: 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, gap inside groups 8 to 12, between sections 48 to 64.

## Layout archetype
Passport-stamp split. First screen: question, the paper's ordering, our right-country versus swapped-country result with its interval and the control, beside one saved image's evidence card and one action ("Open the image bench"). Then the paper half beside our half, each under a heading that names its setting. Then the image bench (filters, list, evidence card, compare row, step-through, export) above the one chart. Then closed disclosures for methods, limits, evidence, reproduction, sources and licenses.

## Signature visualisation
A dot chart of Total balanced accuracy for the five prompt sets on the same 1,664 images, one row each, values printed beside the dots. The correct-country and swapped-country rows carry the accent and the secondary ink; the other three are neutral. No axis tick numbers, so every figure shown is a claim value.

## Control states
Buttons: hairline border, card surface; hover one surface step; pressed state uses aria-pressed with an accent rule on the left; focus is a 3px outline in the text color. Disabled export shows why ("Add at least one image"). Loading text with aria-busy, an explained error with Retry.

## Motion
Only the user-started step-through: one image per 1.5 seconds through the filtered list, stops at the end, Pause button, pauses when the tab is hidden. Under reduced motion the Play button is hidden and the list stays static. No load animations.

## Copy tone
Plain sentences with denominators. Labels in sentence case. No exclamation marks, no hype, no trailing periods on buttons.

## References used
- Dollar Street (Gapminder) photo pages: decided the warm paper neutrals and showing country next to the household object.
- Passport entry stamps: decided the violet ink accent and the stamp shape for the two country conditions.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided weights 400 and 500, sentence-case labels, one accent, no glows or gradients.
- Paper Table 1 layout (prompt set by region): decided one row per prompt set in the chart, Total column only.
