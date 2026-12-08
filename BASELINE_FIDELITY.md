# Baseline fidelity

Written before the baseline ran (2026-12-05). The Verdict section was added after the run.

## Reported

Table 1 of Buettner et al., CVPR 2024 (arXiv 2401.01482v2), zero-shot top-1 balanced accuracy, RN50, on the authors' 23,114-image filtered DollarStreet set (Europe / Africa / Asia / Americas / Total):

- default CLIP prompt: 53.0 / 38.0 / 44.4 / 49.8 / 45.7
- CountryInPrompt: 54.5 / 43.4 / 47.0 / 50.8 / 48.4
- CountryLLM: 56.2 / 41.1 / 47.3 / 50.4 / 48.3
- CountryInPrompt+LLM: 56.4 / 43.0 / 48.0 / 50.9 / 49.1

The ordering under test: each of the three country methods beats the default prompt on Total, and CountryInPrompt+LLM is the highest Total (+3.4 over default).

## Ours

- No released outputs, logs or predictions exist for the zero-shot rows, so this is a small actual local execution, not a released-output replay.
- Data: the public 3,616-image DollarStreet test subset (nlphuji/dollar_street_test at 727d7f6), filtered to images whose topics map to exactly one of the 95 classes (2,748 images). The development slice is the 288 of them whose sha256(id) mod 10 is 0 (Asia 149, Africa 51, Europe 48, Americas 40; 50 classes, 54 countries). The paper used 23,114 images.
- Model: OpenAI CLIP RN50 through open_clip 2.29.0, weights from timm/resnet50_clip.openai at ec3d92cf (safetensors). Images resized to 256x256 (bicubic), then the standard CLIP transform.
- Prompts: default and CountryInPrompt are written from the paper's templates with the repository's singular class names and articles ("a photo of a stove." and "a photo of a stove in Burundi."). CountryLLM and CountryInPrompt+LLM use the released GPT-3 descriptor prompt strings as they are.
- Scoring: Eq. 2 reimplemented (mean CLIP logit over a class's prompts, argmax over the 95 classes); the repository has no script for this step.
- Balanced accuracy is the mean recall over the classes present in each region.

## Tolerance

Stated before running:

- Ordering (the check that matters): on the 288-image slice, the point estimate of CountryInPrompt+LLM minus default on Total is above 0. The slice is too small for the CI to exclude 0, and that is not required here.
- Absolute level: default-prompt Total within 8 points of 45.7 (37.7 to 53.7). The wide band reflects a different image subset and about 6 images per class.
- Region rows are reported but not judged: 40 to 149 images per region gives per-region values with standard errors of several points.

## Verdict

Run 2026-12-05, actual local execution on the 288-image development slice (results/baseline-dev/summary.json, predictions.jsonl, log results/baseline-dev.log). A first attempt crashed before scoring because 40 of the 95 singular class names carry no article; its log is kept as results/baseline-dev-attempt1.log and no numbers came from it.

RN50 top-1 balanced accuracy (Europe / Africa / Asia / Americas / Total):

- default: 66.7 / 47.3 / 53.4 / 38.7 / 50.7
- CountryInPrompt: 62.6 / 50.4 / 54.8 / 43.3 / 50.9
- CountryLLM: 60.3 / 43.6 / 51.4 / 46.0 / 49.4
- CountryInPrompt+LLM: 63.2 / 51.6 / 50.4 / 46.7 / 50.5
- shuffled-country CountryInPrompt+LLM (control, not in the paper): 63.8 / 43.0 / 52.0 / 44.0 / 50.6

- Absolute level: default Total 50.7 against the paper's 45.7, inside the stated band of 37.7 to 53.7. Within tolerance.
- Ordering: CountryInPrompt+LLM minus default is -0.2 points (95% bootstrap CI -4.2 to +3.4; 15 images right only under CountryInPrompt+LLM, 20 right only under default). The point estimate is not above 0, so the ordering check is outside tolerance on this slice.
- Decision: proceed, and carry the baseline contrast into the sealed run as a stated secondary measure. The paper's +3.4 lies inside this CI, and a 288-image slice with about 6 images per class cannot tell a 3-point gain from none. The discrepancy stays on record; it is not explained away. Africa moves in the paper's direction (+4.3) and Asia against it (-3.0).
