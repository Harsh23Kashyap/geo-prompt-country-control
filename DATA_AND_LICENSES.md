# Data and licenses

| Item | Source | Version | License | Shipped here |
|---|---|---|---|---|
| Our code (src, scripts, tests, validate, website) | this package | n/a | MIT (LICENSE) | yes |
| Descriptor pickles and 95-class mapping files | https://github.com/krbuettner/geo_knowledge_prompting_proj | 6b6b51c136b5e70f01c92603e65db99ddf6702c8 | MIT, Copyright (c) 2021 Kaiyang Zhou | no; fetched into private/upstream/ |
| Dollar Street test metadata csv | https://huggingface.co/datasets/nlphuji/dollar_street_test | 727d7f6446526483efcd7ca677ea795f36b8942d, sha256 02bf5ee4329966a94f1b94de858cd69393f39fc6899d0de225b92a7459b680c5 | none on the card; the full mirror https://huggingface.co/datasets/iamshnoo/dollarstreet declares cc-by-4.0; Kaggle terms unread | no |
| Dollar Street images (1,664 used, resized to 256x256) | same dataset zip, HTTP range requests | same revision | as above | no; private/data/ only |
| CLIP RN50 OpenAI weights | https://huggingface.co/timm/resnet50_clip.openai, open_clip_model.safetensors | ec3d92cf63a5f9d591f0d611b736895966c73076, sha256 da0baa37fb2211eee5729ab69ed587eb10d48f5b7076ceeed01552fc3d4cb4ee | MIT per the model card | no |
| Paper | https://arxiv.org/abs/2401.01482v2 | v2 | arXiv distribution license | no |

The site shows image ids, countries, regions and class names from the Dollar Street metadata. It shows no photos and no household names.

Open: the Dollar Street license is taken from a mirror's card, not from Gapminder's own terms.
