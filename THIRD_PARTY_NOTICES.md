# Third-party notices

## unslop design checklist
The site's design review used the signs list from unslop by Damir Sokolovsky (https://x.com/heydamir), commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No unslop code or text is copied into the site; the review in website/UNSLOP_REVIEW.md follows its checklist.

## Dollar Street
Image ids, countries and class names shown on the site come from the Dollar Street test metadata by Gapminder, CC BY 4.0. No photos and no household names are shown.

## Site build tools
Vite and TypeScript (MIT) are build-time dependencies listed in website/package.json.

## geo_knowledge_prompting_proj
The released descriptor files and the 95-class mapping files come from https://github.com/krbuettner/geo_knowledge_prompting_proj at commit 6b6b51c136b5e70f01c92603e65db99ddf6702c8, MIT License, Copyright (c) 2021 Kaiyang Zhou. They are read from private/upstream/ at run time and not copied into this package. src/geoprobe.py is our own code.

## Python packages
torch 2.5.1 (BSD-3-Clause), open_clip_torch 2.29.0 (MIT), numpy 2.1.3 (BSD), pillow 11.0.0 (MIT-CMU), safetensors 0.4.5 (Apache-2.0) and pytest 8.3.4 (MIT), pinned in environment/uv.lock.

## CLIP RN50 weights
OpenAI CLIP RN50 weights as packaged at https://huggingface.co/timm/resnet50_clip.openai (revision ec3d92cf63a5f9d591f0d611b736895966c73076), MIT per the model card. Not redistributed.
