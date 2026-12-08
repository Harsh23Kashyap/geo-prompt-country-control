# Findings: does the right country matter in country-aware CLIP prompts?

Paper: Buettner, Malakouti, Li and Kovashka, "Incorporating Geo-Diverse Knowledge into Prompting for Increased Geographical Robustness in Object Recognition", CVPR 2024 (arXiv 2401.01482v2). Model: open_clip RN50, zero-shot, top-1 balanced accuracy. Data: 1,664 single-label DollarStreet test images (54 classes. Asia 751, Americas 341, Africa 321, Europe 251), a cohort fixed by a hash rule before any of it was scored.

## Primary result

The result is inconclusive. CountryInPrompt+LLM prompts that use the image's own country scored 53.6% Total balanced accuracy. The full CountryInPrompt+LLM prompt set of a different country (the shuffled-country control, a fixed derangement of 63 countries) scored 53.2%. The difference is +0.38 points (95% paired bootstrap CI -1.13 to +1.88, SE 0.76). On 165 of 1,664 images exactly one of the two was right: 87 right only with the correct country, 78 right only with the shuffled one.

Under the sealed protocol this misses both targets. The CI includes 0, so it does not show that country knowledge helps. The upper bound of 1.88 is past the 1.5-point equivalence margin, so it does not show a tie either. The discordant count of 165 clears the floor of 60.

The run also missed the precision floor. The observed SE of 0.76 is above the 0.55 floor, which the 288-image development slice had projected at 0.52. The slice underestimated the variance on the cohort, so the cohort was too small to decide the question.

Evidence label: actual local execution, with a separately implemented local validation and a clean rerun.

## Control and baseline beside it

Total balanced accuracy on the same 1,664 images:

- default prompt: 51.5%
- CountryInPrompt: 53.3%
- CountryLLM: 52.2%
- CountryInPrompt+LLM: 53.6%
- shuffled-country control: 53.2%

The paper's ordering holds on this cohort. Each of the three country methods beats the default prompt, and CountryInPrompt+LLM has the highest Total. CountryInPrompt+LLM minus default is +2.06 points (95% CI +0.22 to +3.91, with 128 images right only with CountryInPrompt+LLM and 84 right only with default). The paper reports +3.4 on its 23,114-image set. The shuffled control sits 1.68 points above default, inside the gain of the correct-country prompts.

By region, descriptive only: in Africa, correct minus shuffled is -2.44 points (CI -5.49 to +0.47, 44 discordant images, 321 images). In Asia it is +0.24 (CI -1.65 to +2.24, 64 discordant images, 751 images).

## What failed

- On the 288-image development slice the baseline ordering check failed: CountryInPrompt+LLM minus default was -0.2 points (CI -4.2 to +3.4). It holds on the 1,664-image cohort, as above.
- The precision floor was missed, as described under the primary result.

## Checks

- A validator written separately from the scoring code (validate/validate_eval.py) rebuilt the cohort from the public csv and class files and recomputed all 25 Table 1 cells, the primary difference, CI, SE and discordant counts. Every value matched. It rejected 5 of 5 planted corruptions.
- A clean rerun of the sealed script, with the image features re-encoded, gave identical predictions for all 5 methods on 1,664 of 1,664 images.
- The validator does not check the wrong-country assignment or the raw CLIP scores, because the outputs keep only the predicted class.

## Limits

- One model (RN50), zero-shot only, on 1,664 of the 2,748 single-label test images in the 95 classes. The paper used 23,114 images, so absolute accuracies are not comparable. The default prompt scored 51.5% here and 45.7% in the paper.
- The control uses one fixed derangement (seed 0) of the 63 countries. A different derangement could give a different gap.
- Only the released CountryInPrompt+LLM descriptors were used. The paper's Eq. 2 scoring has no released code and was reimplemented from the text.

## Unrun

- The remaining 796 images (hash residues 7 to 9), which would bring the cohort to 2,460 and the projected SE to about 0.43 (unrun).
- ViT-B/32, the paper's second backbone (unrun, not registered).
