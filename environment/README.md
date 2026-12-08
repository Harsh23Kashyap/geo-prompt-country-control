# Environment setup on a fresh machine

Needs uv (any recent release) and network access to huggingface.co. CPU only; about 1 GB of disk.

```
cd environment
uv sync --python 3.12          # installs the pins in uv.lock into environment/.venv
```

Inputs to place under private/ (not redistributed here):

1. `private/upstream/geo_knowledge_prompting_proj`: `git clone https://github.com/krbuettner/geo_knowledge_prompting_proj` and check out 6b6b51c136b5e70f01c92603e65db99ddf6702c8 (MIT).
2. `private/upstream/dollar_street_test.csv` from https://huggingface.co/datasets/nlphuji/dollar_street_test at revision 727d7f6446526483efcd7ca677ea795f36b8942d.
3. `private/models/open_clip_model.safetensors` and `open_clip_config.json` from https://huggingface.co/timm/resnet50_clip.openai at revision ec3d92cf63a5f9d591f0d611b736895966c73076.

Check the sha256 values against FEASIBILITY.md. Images are fetched on first use by `src/geoprobe.py` through HTTP range requests into `private/data/images256/`.

Run the tests with `environment/.venv/bin/python -m pytest -q tests` from the package root.
