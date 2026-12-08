# validate

- `validate_eval.py [run-name]`: recomputes the cohort, all Table 1 cells, the primary difference, CI, SE and discordant counts from the saved predictions, without importing src/ or scripts/. Writes results/<run>-validation.json and runs 5 planted-corruption tests.
- `compare_rerun.py <run-a> <run-b>`: compares two runs field by field and writes results/rerun.json.

Both need the inputs in private/upstream/ (see environment/README.md).
