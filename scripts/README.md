# scripts

- `run_eval.py`: the sealed evaluation runner (`--run-name <name>`, `--check-only` to test the seal). Sealed in results/freeze.json.
- `launch_eval.py`: runs `run_eval.py` once and writes a receipt to results/. It imports the toolkit from a path on the original laptop.
- `run_baseline_dev.py`: the pre-seal baseline on the 288-image development slice. Same toolkit path note.
