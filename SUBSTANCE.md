# Substance

## What an expert learns

On 1,664 DollarStreet images with RN50, CountryInPrompt+LLM prompts from a fixed wrong country recover most of the CountryInPrompt+LLM gain (53.2% against 53.6%, default 51.5%), but the paired difference of +0.38 points (CI -1.13 to +1.88) is too imprecise to separate country knowledge from prompt ensembling.

## Strongest objection

The control swaps in the full prompt set of another country from a random derangement of 63 countries. If many GPT-3 descriptors for a class read alike across countries, any country's set carries the same generic content, and a gap near zero would then say little about whether the right country matters. Add to that the missed precision floor (SE 0.76 against 0.55) and a single backbone, and the result does not bear on the paper's claim either way.

## Auditor verdict

Accept. Each of the 16 claims resolves to its evidence and appears on the site; the independent validator recomputed the primary difference and rejected 5 of 5 planted corruptions, and the clean rerun matched on 1,664 of 1,664 images for all 5 methods. The finding is inconclusive by design of the protocol (CI -1.13 to +1.88 points), not thin: it states its denominator, its missed precision floor (SE 0.76 against 0.55) and its single backbone.
