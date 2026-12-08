# Protocol: does the right country matter in country-aware CLIP prompts?

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `python3 -m prt seal`. Only the 288-image development slice has been scored (results/exposure-ledger.md). The evaluation cohort has not been fetched or scored.

## Question

In Buettner et al. (CVPR 2024), CountryInPrompt+LLM prompts raise zero-shot CLIP accuracy on DollarStreet. Does that gain need the image's own country, or does a matched set of descriptors from a different country do as well?

## Hypothesis

Mechanism: if the gain comes from country-specific knowledge, descriptors written for the image's country should match the image better than descriptors written for another country for the same class. If it comes from averaging about 8 text prompts per class, any country's descriptors should score about the same.

Outcomes that can be told apart:

- Country knowledge: correct minus shuffled on Total is above 0 and the 95% CI excludes 0.
- Ensembling only (tie): the 95% CI lies inside plus or minus 1.5 points.
- Inconclusive: neither.

## Data

- DollarStreet test subset, nlphuji/dollar_street_test at 727d7f6446526483efcd7ca677ea795f36b8942d (csv sha256 02bf5ee4...b680c5), images read from the archive by HTTP range request and resized to 256x256 (bicubic).
- Released GPT-3 descriptor prompts for CountryInPrompt+LLM, krbuettner/geo_knowledge_prompting_proj at 6b6b51c (sha256 40edf7d6...19866), read without unpickling.
- Labels: images whose topics map to exactly one of the paper's 95 classes through the repository mapping files (2,748 of 3,616).

## Evaluation cohort

- Rule fixed now: single-label images with sha256(id) mod 10 in 1 to 6. That gives 1,664 images (Asia 751, Americas 341, Africa 321, Europe 251; 54 classes).
- Development slice used before the seal: sha256(id) mod 10 equal to 0 (288 images). It is excluded from the cohort.
- Residues 7 to 9 (796 images) are held back unscored. The cohort is the smallest fixed share that clears the precision floor in the Analysis plan.

## Methods

- OpenAI CLIP RN50 via open_clip 2.29.0, timm/resnet50_clip.openai at ec3d92cf (safetensors sha256 da0baa37...cb4ee), CPU, float32.
- Scoring (paper Eq. 2): for each image, the score of class c is the mean of the scaled cosine logits between the image and every prompt for c under the chosen country; the prediction is the argmax over all 95 classes.
- Treatment: CountryInPrompt+LLM prompts for the image's own country.
- Also scored, as in Table 1: default prompt ("a photo of a stove."), CountryInPrompt ("a photo of a stove in Burundi."), CountryLLM.
- Code: src/geoprobe.py, runner scripts/run_eval.py, tests tests/test_geoprobe.py, environment environment/uv.lock.
- Mechanism check: the shuffled control below. It isolates the country identity while holding the descriptor count, prompt template and class names fixed.

## Control

Shuffled-country CountryInPrompt+LLM: each image is scored with the full CountryInPrompt+LLM prompt set of a different country, taken from a fixed derangement of the 63 countries (numpy default_rng seed 0, `derangement` in src/geoprobe.py). The control has the same number of prompts per class, the same template and the same LLM source, so it is the strongest equally informed control available without new generation.

## Primary endpoint

Total top-1 balanced accuracy (mean recall over classes present) of CountryInPrompt+LLM minus shuffled-country CountryInPrompt+LLM, RN50, on the 1,664-image cohort. Numerical target for "country knowledge": difference above 0 with the 95% CI excluding 0. Target for "tie": 95% CI inside plus or minus 1.5 points.

## Analysis plan

- Independent unit: the image. Resampling is clustered by class (images are resampled within each class), so the per-class recall structure of balanced accuracy is kept.
- Method: paired bootstrap, 10,000 resamples, numpy default_rng seed 0, percentile 95% CI.
- Discriminating-power check (development slice, 288 images): the bootstrap SE of correct minus shuffled was 1.26 points, with 22 discordant images (11 each way). Scaling the SE by the square root of the image count gives 0.52 points at 1,664 images, a minimum detectable effect of 1.5 points at 80% power and two-sided alpha 0.05 (2.8 x SE), and a CI half-width of about 1.0 point.
- Precision floor: projected SE at most 0.55 points. The smallest cohort that clears it is about 1,500 images (288 x (1.26 / 0.55) squared); 6 of 10 hash residues (1,664 images) is the smallest fixed share above that.
- Design change made before the seal, and why: the first plan used all 2,460 non-development images and a 1.0-point equivalence margin. At 2,460 images the projected SE is 0.43 points and the CI half-width 0.84, which leaves a tie claim possible only when the point estimate is within 0.16 of 0. The margin was widened to 1.5 points (44% of the paper's +3.4 RN50 gain of CountryInPrompt+LLM over default) and the cohort cut to the smallest share that clears the matching floor, which also cuts the image download from about 41 to about 28 minutes.
- Baseline ordering: the dev SE of CountryInPrompt+LLM minus default was 1.93 points, projecting to 0.80 at 1,664 images, so a true +3.4 gain would sit about 4 SE from 0 and is resolvable.
- Discordant-pair floor: at least 60 images on which exactly one of correct and shuffled is right (dev rate projects to about 127). Below 60 the result is called inconclusive.
- Equivalence margin for a tie: plus or minus 1.5 points.
- Inconclusive: the CI includes 0 and reaches past plus or minus 1.5, or the discordant floor is missed.
- Seeds: derangement seed 0, bootstrap seed 0. Inference is deterministic on CPU.

## Secondary measures

- The four Table 1 rows (default, CountryInPrompt, CountryLLM, CountryInPrompt+LLM) per region and Total on the cohort, and CountryInPrompt+LLM minus default with its paired bootstrap CI, as the baseline-ordering check that failed on the dev slice (BASELINE_FIDELITY.md).
- Correct minus shuffled within Africa and within Asia, the regions where the paper reports the largest country gains. Descriptive only, no claim.

## Costs

- Download: about 28 minutes for 1,664 images at the measured rate of about 1 image per second with 32 parallel range requests; about 170 MB of PNG files under private/data.
- Compute: the development run (288 images, 5 scoring passes, text prompts re-encoded per country and method) took 980 s (about 16 minutes) once it held the heavy lock. Text encoding does not depend on the image count, so the cohort run is estimated at 25 to 35 minutes; this estimate is not measured.

## Rerun tolerance

A clean rerun from the same inputs and lockfile must give identical predictions on at least 99.5% of images and the same primary difference within 0.1 points. Larger gaps are recorded as a reproducibility failure.

## Failure handling

- If any image fails to download after 4 attempts, the run stops; the image is not dropped silently. A rerun with the same cohort rule goes to a new run directory, and the cause goes in an AMENDMENT-1.md.
- If the seal check fails, run_eval.py refuses to start.
- Results directories are never overwritten; failed attempts keep their logs.

## Validation scope

- Validated here: the scoring formula, balanced accuracy, the derangement, the cohort split and the pickle reader, by unit tests (8 tests).
- Not validated: agreement with the authors' own pipeline (they release no zero-shot predictions), the 23,114-image set, and other encoders (ViT-B/32 and ViT-B/16 are out of scope for this run).

## Unrun

- The sealed evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py --run-name eval-1`
- Independent validation of the outputs (a separate agent, later stage).
- The same contrast for ViT-B/32 (secondary encoder in SELECTION.md): not registered here.
