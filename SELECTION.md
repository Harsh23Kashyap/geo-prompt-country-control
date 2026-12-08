# Paper selection

Quick depth (speed first). I shortlisted two candidates and took the first that passed the feasibility gate. The second was not assessed.

## Candidate 1: Incorporating Geo-Diverse Knowledge into Prompting for Increased Geographical Robustness in Object Recognition

- Venue and year: CVPR 2024, pages 13515 to 13524 (per the repository citation). arXiv 2401.01482v2, 29 Mar 2024.
- Authors: Kyle Buettner, Sina Malakouti, Xiang Lorraine Li, Adriana Kovashka. Kovashka is last (senior) author. Affiliations printed on the paper: Intelligent Systems Program and Department of Computer Science, University of Pittsburgh. The paper is also on her official publications page under 2024 (CVPR, June 2024).
- Open access: https://arxiv.org/abs/2401.01482v2 (PDF, 17 pages including supplement)
- Code: https://github.com/krbuettner/geo_knowledge_prompting_proj at commit 6b6b51c136b5e70f01c92603e65db99ddf6702c8. LICENSE file read: MIT, "Copyright (c) 2021 Kaiyang Zhou" (inherited from the CoOp/Dassl code base it builds on).
- Released artifacts used: GPT-3 davinci-003 descriptor prompts for 63 countries by 95 classes, in two variants (CountryLLM, and country in prompt plus LLM). Both are plain dict, list and string pickles. An opcode scan found no GLOBAL or REDUCE opcodes, so they can be decoded by an opcode-level reader without unpickling. The 95-class mapping text files are also released.
- Data: Dollar Street test subset on Hugging Face, nlphuji/dollar_street_test at revision 727d7f6446526483efcd7ca677ea795f36b8942d. It has 3,616 images, and 2,748 of them carry a single label among the paper's 95 classes (Asia 1,278, Americas 532, Africa 524, Europe 414; 54 of 95 classes present). The images are in an 11.4 GB zip whose server accepts HTTP range requests, so single images can be fetched without the whole archive. Dataset license: the Dollar Street dataset is published by MLCommons. The full mirror iamshnoo/dollarstreet declares cc-by-4.0. The nlphuji card declares none. The original Kaggle page needs a login, so I did not read its license there. Open question for the next stage.
- Model: OpenAI CLIP ViT-B/32 and RN50 through open_clip. Safetensors weights exist at timm/vit_base_patch32_clip_224.openai (605 MB) and timm/resnet50_clip.openai (408 MB), to be kept in the shared cache.

### Feasibility gate

- Authorship: pass (senior author, Pitt affiliation printed on the paper).
- Access: pass (arXiv PDF).
- Artifact: pass. MIT code, and the released descriptor files are the expensive LLM part. The zero-shot descriptor scoring (Eq. 1 and 2) is not a separate script in the repo, so it will be reimplemented from the equations, which comes to about 30 lines.
- Data: pass with a scale-down. The 2,748-image public test subset replaces the paper's 23,114-image filtered set.
- Compute fit: pass. Inference only on CPU: 2,748 image embeddings plus about 63 x 95 x 8 descriptor prompts (roughly 48,000 short texts) per variant. Conservative estimate under 15 minutes per run for one encoder. No training, no LLM generation, no compiling.
- Scale: borderline for ViT-B/32. The Table 1 gains are +0.4 to +1.1 Total top-1 balanced accuracy, which a 2,748-image paired test may not resolve. RN50 gains are larger (+2.7 CountryInPrompt, +3.4 CountryInPrompt+LLM Total), so RN50 should be the primary encoder, with a paired bootstrap and the discordant-pair count reported.
- Result: PASS.

### Substance scores

- Scientific value 22 of 30: a clear, testable claim that country-specific text knowledge improves CLIP on non-Western images.
- Centrality 20 of 25: geographic robustness is in her current NSF-funded line of work (her home page), though not her flagship ads topic.
- Headroom 15 of 20: small reported gains, LLM descriptors never checked for accuracy, and income effects left open, all of which give room to extend.
- Scale invariance 9 of 15: the zero-shot comparison runs unchanged on fewer images, but small effects lose power.
- Application and fit 8 of 10: inference-only probe with released checkpoints, a good fit for a CPU laptop.
- Total 74 of 100.

## Candidate 2: Benchmarking VLMs' Reasoning About Persuasive Atypical Images

- Venue and year: WACV 2025 (per her official publications page).
- Authors: Sina Malakouti, Aysan Aghazadeh, Ashmit Khandewal, Adriana Kovashka (from the publications page).
- Not assessed further: candidate 1 passed the gate first, as the speed-first rule says.

## Chosen paper

Chosen paper: Incorporating Geo-Diverse Knowledge into Prompting for Increased Geographical Robustness in Object Recognition (CVPR 2024). Primary experiment to reproduce: Table 1 zero-shot comparison of the default CLIP prompt against CountryInPrompt, CountryLLM and CountryInPrompt+LLM, as top-1 balanced accuracy per continent, using released descriptors on the public Dollar Street test subset. RN50 is primary and ViT-B/32 secondary.

Why it won: it was the first candidate that passed the gate. The expensive part (GPT-3 descriptors) is released, the model is a small public checkpoint, the data is public, and the run is inference only on CPU.
