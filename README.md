# Country-aware CLIP prompts with a shuffled-country control

A small reproduction and extension of Buettner, Malakouti, Li and Kovashka, "Incorporating Geo-Diverse Knowledge into Prompting for Increased Geographical Robustness in Object Recognition", CVPR 2024 (https://arxiv.org/abs/2401.01482v2).

## Question

The paper adds country names and LLM-written country descriptors to CLIP prompts and reports higher accuracy on Dollar Street. We asked whether the gain needs the image's own country, or whether another country's descriptors help just as much.

## Finding

The result is inconclusive. On 1,664 single-label Dollar Street test images (54 classes), open_clip RN50 zero-shot:

- own-country CountryInPrompt+LLM prompts: 53.6% Total balanced accuracy
- shuffled-country control (a fixed derangement of 63 countries, seed 0): 53.2%
- difference +0.38 points, 95% paired bootstrap CI -1.13 to +1.88, SE 0.76; 165 of 1,664 images discordant (87 right only with the own country, 78 only with the shuffled one)

The CI includes 0, so the run does not show that the right country helps. Its upper bound is past the 1.5-point equivalence margin, so it does not show a tie either. The SE of 0.76 missed the 0.55 precision floor written in PROTOCOL.md.

## What was reproduced, extended and measured

- Reproduced (secondary): the Table 1 zero-shot rows on the same cohort. Default 51.5%, CountryInPrompt 53.3%, CountryLLM 52.2%, CountryInPrompt+LLM 53.6%. CountryInPrompt+LLM minus default is +2.06 points (CI +0.22 to +3.91); the paper reports +3.4 on 23,114 images. On the 288-image development slice the same check failed (-0.2 points).
- Extended: the shuffled-country control, sealed before scoring (results/freeze.json).
- Checked: a validator written apart from the scoring code recomputed every reported number and rejected 5 of 5 planted corruptions; a clean rerun gave identical predictions on 1,664 of 1,664 images for all 5 methods.
- The website lets a reader filter the 165 discordant images by region and side, open each one's predictions under all 5 methods and export a note.

## How to run

From the package folder:

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python -B scripts/run_eval.py --check-only
environment/.venv/bin/python -B validate/validate_eval.py eval-1
environment/.venv/bin/python -B validate/compare_rerun.py eval-1 rerun-1
```

The full evaluation (`scripts/run_eval.py --run-name <name>`) fetches about 1,664 images and runs CLIP on CPU; it took 2,792 s here. Inputs it needs (code clone, csv, weights) are listed in environment/README.md.

Site: `cd website && npm ci && npm run build && npm run check && npm run preview`.

## Evidence labels

Primary and secondary numbers: actual local execution, separately implemented local validation, clean rerun. Site: locally QA checked. Deployment: awaiting deployment.

## Limits

- One model (RN50), zero-shot only, 1,664 of the 2,748 single-label test images; absolute accuracies are not comparable with the paper's 23,114-image set.
- One derangement of countries; another could give a different gap.
- The paper's Eq. 2 scoring has no released code and was reimplemented from the text.
- Unrun: the remaining 796 images (hash residues 7 to 9) and ViT-B/32.

## Licenses and credits

Our code: MIT (LICENSE). Descriptors and class files: geo_knowledge_prompting_proj, MIT. Dollar Street metadata: Gapminder, CC BY 4.0. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This work was done with AI assistance. It is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
