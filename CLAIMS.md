# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root.

## C1 (actual local execution)

On 1,664 DollarStreet test images, CountryInPrompt+LLM prompts with the image's own country scored 53.6% Total balanced accuracy with RN50, against 53.2% with the prompt set of a different country.

Evidence: results/eval-1/summary.json#/tables/country_in_prompt_llm/Total, results/eval-1/summary.json#/tables/shuffled/Total, results/eval-1/summary.json#/n_images

Display values: 1,664, 1664, 53.6, 53.2, 50

## C2 (actual local execution)

The difference is +0.38 points (95% paired bootstrap CI -1.13 to +1.88, SE 0.76), so the result is inconclusive: it shows neither a country-knowledge gain nor a tie within 1.5 points.

Evidence: results/eval-1/summary.json#/primary_correct_minus_shuffled, PROTOCOL.md

Display values: 0.38, 95, 1.13, 1.88, 0.76, 1.5

## C3 (actual local execution)

On 165 of 1,664 images exactly one of the two was right: 87 with the correct country and 78 with the wrong one.

Evidence: results/eval-1/summary.json#/primary_correct_minus_shuffled/discordant_a_right, results/eval-1/summary.json#/primary_correct_minus_shuffled/discordant_b_right

Display values: 165, 1,664, 87, 78, 60

## C4 (actual local execution)

The observed SE of 0.76 is above the 0.55 precision floor that the 288-image development slice projected at 0.52, so the cohort was too small to decide the question.

Evidence: results/eval-1/summary.json#/primary_correct_minus_shuffled/se, PROTOCOL.md, results/exposure-ledger.md

Display values: 0.76, 0.55, 288, 0.52

## C5 (actual local execution)

Total balanced accuracy was 51.5% for the default prompt, 53.3% for CountryInPrompt, 52.2% for CountryLLM and 53.6% for CountryInPrompt+LLM, so the paper's ordering holds on this cohort.

Evidence: results/eval-1/summary.json#/tables

Display values: 51.5, 53.3, 52.2, 53.6

## C6 (actual local execution)

CountryInPrompt+LLM minus default is +2.06 points (95% CI +0.22 to +3.91; 128 images right only with CountryInPrompt+LLM, 84 only with default), against +3.4 in the paper on 23,114 images.

Evidence: results/eval-1/summary.json#/baseline_cip_llm_minus_default, BASELINE_FIDELITY.md

Display values: 2.06, 95, 0.22, 3.91, 128, 84, 3.4, 23,114, 23114

## C7 (actual local execution)

The shuffled-country control sits 1.68 points above the default prompt.

Evidence: results/eval-1/summary.json#/tables/shuffled/Total, results/eval-1/summary.json#/tables/default/Total

Display values: 1.68

## C8 (actual local execution)

By region, correct minus shuffled is -2.44 points in Africa (CI -5.49 to +0.47, 44 discordant, 321 images) and +0.24 in Asia (CI -1.65 to +2.24, 64 discordant, 751 images); these are descriptive only.

Evidence: results/eval-1/summary.json#/secondary_by_region, PROTOCOL.md

Display values: 2.44, 5.49, 0.47, 44, 321, 0.24, 1.65, 2.24, 64, 751

## C9 (locally frozen)

The cohort has 54 classes: Asia 751, Americas 341, Africa 321, Europe 251 images.

Evidence: PROTOCOL.md, results/eval-1-validation.json

Display values: 54, 751, 341, 321, 251

## C10 (actual local execution)

On the 288-image development slice, CountryInPrompt+LLM minus default was -0.2 points (CI -4.2 to +3.4), so the baseline ordering check failed there.

Evidence: BASELINE_FIDELITY.md, results/baseline-dev

Display values: 288, 0.2, 4.2, 3.4

## C11 (separately implemented local validation)

A separately written validator recomputed all 25 Table 1 cells and the primary statistics with matching values and rejected 5 of 5 planted corruptions.

Evidence: results/eval-1-validation.json, validate/validate_eval.py

Display values: 25, 1, 5

## C12 (clean rerun)

A clean rerun gave identical predictions for all 5 methods on 1,664 of 1,664 images.

Evidence: results/rerun.json

Display values: 5, 1,664, 1664

## C13 (actual local execution)

The default prompt scored 51.5% here and 45.7% in the paper, whose set has 23,114 images, so absolute accuracies are not comparable.

Evidence: results/eval-1/summary.json#/tables/default/Total, BASELINE_FIDELITY.md

Display values: 51.5, 45.7, 23,114, 23114

## C14 (unrun)

Unrun: the other 796 images (cohort 2,460, projected SE about 0.43) and the ViT-B/32 backbone.

Evidence: PROTOCOL.md

Display values: 796, 2,460, 2460, 0.43, 32

## C15 (actual local execution)

Paper: Buettner, Malakouti, Li and Kovashka, CVPR 2024, arXiv 2401.01482v2; model open_clip RN50.

Evidence: SOURCES.md

Display values: 2024, 2401.01482, 2, 50

## C16 (locally frozen)

The shuffled-country control scores each image with the full CountryInPrompt+LLM prompt set of a different country, from a fixed derangement of the 63 countries (seed 0).

Evidence: PROTOCOL.md, src/geoprobe.py

Display values: 63, 0
