# Feasibility

## Tools (actual local execution, 2026-12-05)

- uv 0.11.31, CPython 3.12.13 (uv-managed), macOS arm64, CPU only.
- torch 2.5.1, open_clip_torch 2.29.0, numpy 2.1.3, pillow 11.0.0, safetensors 0.4.5, pytest 8.3.4.
- Lockfile: environment/uv.lock (sha256 0e6934f8f665e5641a25d0da912fe336f82090963fe09c05c42ae22f793ede84), from environment/pyproject.toml.

## Install commands used

```
cd environment
UV_CACHE_DIR=<shared cache>/uv uv lock --python 3.12
UV_CACHE_DIR=<shared cache>/uv uv sync --python 3.12
```

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| CLIP RN50 weights, timm/resnet50_clip.openai, open_clip_model.safetensors (MIT per the model card) | ec3d92cf63a5f9d591f0d611b736895966c73076 | da0baa37fb2211eee5729ab69ed587eb10d48f5b7076ceeed01552fc3d4cb4ee |
| open_clip_config.json, same repo | ec3d92cf63a5f9d591f0d611b736895966c73076 | a3991d6ba6ace5caf9443b08367036f90972b5263632d0ee44b2bb468a26b64a |
| DollarStreet test csv, nlphuji/dollar_street_test | 727d7f6446526483efcd7ca677ea795f36b8942d | 02bf5ee4329966a94f1b94de858cd69393f39fc6899d0de225b92a7459b680c5 |
| DollarStreet test image zip (11,366,280,083 bytes; read by range requests, never downloaded whole) | 727d7f6446526483efcd7ca677ea795f36b8942d | LFS oid 62e1481d6846610bda949a02ee4bc4e419b472a93b6a49ec472204e60fdd69ed |
| CountryLLM descriptor pickle, krbuettner/geo_knowledge_prompting_proj | 6b6b51c136b5e70f01c92603e65db99ddf6702c8 | 16fa48c55bf76614c58ec8f9deef7610dac18ae20bcb05eb1980b28bc4720f89 |
| CountryInPrompt+LLM descriptor pickle, same repo | 6b6b51c136b5e70f01c92603e65db99ddf6702c8 | 40edf7d6da9a34c8c33cc7cb89a5a110b16f67667c9a5b1b5c0f890fde419866 |

The descriptor pickles are never unpickled. Their opcode census has only PROTO, FRAME, EMPTY_DICT, EMPTY_LIST, MEMOIZE, MARK, SHORT_BINUNICODE, APPENDS, SETITEMS, BINGET, LONG_BINGET and STOP, so src/geoprobe.py rebuilds them with a small stack reader that raises on any other opcode (tested against a numpy pickle in tests/test_geoprobe.py).

Weights and images are kept in the package's private/ folder (408 MB plus about 100 KB per image) rather than the shared cache, because the shared cache was at its 18 GB cap when this stage ran.

## Preflight

- 8 of 8 unit tests pass (tests/test_geoprobe.py).
- Cohort rule reproduces the earlier count: 2,748 single-label images out of 3,616; development slice 288, evaluation cohort 2,460, disjoint.
- All 63 countries in the test csv have keys in both descriptor files, and all 95 class names are present for each.
- Image fetch speed by range request: measured at roughly 1 image per second with 32 parallel requests (186 images in about 3 minutes). The 2,460-image evaluation cohort would need about 40 minutes of download.
- Shell note: one Range request of 1 MB took 0.9 to 7.5 s (3 trials), so fetches retry up to 4 times with a 30 s timeout.
