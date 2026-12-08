# Exposure ledger

Every look at labelled data before the seal. The evaluation cohort (2,460 images, sha256(id) mod 10 not 0) is not scored before the seal.

| Date | Data seen | Images | What was computed | Why |
|---|---|---|---|---|
| 2026-12-05 | csv metadata of all 3,616 test images | 3,616 | label filter counts per region and class | define the cohort rule |
| 2026-12-05 | development slice (sha256(id) mod 10 is 0) | 288 | RN50 predictions for default, CountryInPrompt, CountryLLM, CountryInPrompt+LLM and the shuffled-country control; Total and region balanced accuracy; paired bootstrap | baseline fidelity and discriminating-power check |
