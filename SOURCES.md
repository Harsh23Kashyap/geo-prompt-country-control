# Sources

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Paper: Buettner, Malakouti, Li, Kovashka, "Incorporating Geo-Diverse Knowledge into Prompting for Increased Geographical Robustness in Object Recognition", CVPR 2024 | https://arxiv.org/abs/2401.01482v2 | arXiv v2, PDF sha256 cfe2e19192e3af1df81d163f1dcce39db3312b4058b6dc497258ebc29df32c8e | arXiv non-exclusive distribution license (not checked further) | Method, Table 1 numbers, limitations |
| Project page | https://krbuettner.github.io/GeoKnowledgePrompting | read 2026-12-05 | not stated | Link to the code repository |
| Code: geo_knowledge_prompting_proj | https://github.com/krbuettner/geo_knowledge_prompting_proj | 6b6b51c136b5e70f01c92603e65db99ddf6702c8 | MIT, Copyright (c) 2021 Kaiyang Zhou | Released GPT-3 descriptor prompts (two pickles, sha256 16fa48c5... CountryLLM and 40edf7d6... CountryInPrompt+LLM) and the 95-class mapping files; zero-shot code read for prompt format |
| Dollar Street test subset | https://huggingface.co/datasets/nlphuji/dollar_street_test | 727d7f6446526483efcd7ca677ea795f36b8942d; csv sha256 02bf5ee4329966a94f1b94de858cd69393f39fc6899d0de225b92a7459b680c5 | none declared on the card; see next row | Evaluation images and labels (3,616 images, 2,748 single-label in the 95 classes) |
| Dollar Street full mirror (license reference only) | https://huggingface.co/datasets/iamshnoo/dollarstreet | 57026cadbdd851d02dd74361ca5ca176f9a57760 | cc-by-4.0 (declared on the card) | License cross-check; not downloaded |
| Dollar Street dataset paper: Gaviria Rojas et al., NeurIPS 2022 Datasets and Benchmarks | https://openreview.net/forum?id=qnfYsave0U4 | 2022 | not checked | Dataset citation |
| CLIP ViT-B/32 OpenAI weights | https://huggingface.co/timm/vit_base_patch32_clip_224.openai | open_clip_model.safetensors, 605,143,284 bytes; revision to pin at download | per model card (to check at download) | Planned image and text encoder |
| CLIP RN50 OpenAI weights | https://huggingface.co/timm/resnet50_clip.openai | open_clip_model.safetensors, 408,291,932 bytes; revision to pin at download | per model card (to check at download) | Planned primary encoder |
| Adriana Kovashka home, contact and publications pages | https://people.cs.pitt.edu/~kovashka/ | read 2026-12-05 | n/a | Authorship and affiliation check |
