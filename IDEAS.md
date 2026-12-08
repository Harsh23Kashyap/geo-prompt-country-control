# Ideas

## Candidates

1. Shuffled-country control. Score each image with CountryInPrompt+LLM prompts taken from a different country (a fixed derangement of the 63 countries), so the descriptor count and prompt format stay the same and only the country is wrong. Cost: one extra scoring pass, no new text generation.
2. Income split. Compare the CountryInPrompt+LLM gain over the default prompt for households below and above the median DollarStreet income, using the income field already in the test csv. The paper names income effects as open.
3. Ensembling-matched default. Replace the single default prompt with an ensemble of generic CLIP templates of the same count as the descriptors, to measure how much of the gain a country-free ensemble recovers. Needs a choice of templates, which adds a free parameter.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Menon and Vondrick, ICLR 2023 (the paper's GeneralLLM baseline, ref [30]), which uses class descriptors without geography and does not test a wrong-country control. Within Buettner et al. (CVPR 2024), no table or figure scores images with descriptors from the wrong country.

## Chosen hypothesis

Candidate 1. Mechanism: if the CountryInPrompt+LLM gain comes from country-specific knowledge, the right country's descriptors should match the image better than another country's descriptors for the same class. If the gain comes from averaging many text prompts, any country's descriptors should do about as well.

Outcomes that can be told apart, on RN50 Total top-1 balanced accuracy over the evaluation cohort:

- Country knowledge: correct minus shuffled is above 0 and its 95% CI excludes 0.
- Ensembling only: the 95% CI of correct minus shuffled lies inside plus or minus 1.0 point.
- Inconclusive: neither of the above.

A secondary check reads the same contrast in Africa and Asia, where the paper reports the largest country gains.
