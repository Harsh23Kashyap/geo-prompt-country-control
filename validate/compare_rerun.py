"""Compare a clean rerun directory with the sealed run under PROTOCOL.md Rerun tolerance; writes results/rerun.json.

    environment/.venv/bin/python -B validate/compare_rerun.py eval-1 rerun-1
"""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ["default", "country_in_prompt", "country_llm", "country_in_prompt_llm", "shuffled"]
AGREE_MIN, PRIMARY_TOL = 0.995, 0.001  # 99.5% identical predictions, 0.1 points


def load(run):
    d = os.path.join(PKG, "results", run)
    with open(os.path.join(d, "predictions.jsonl"), encoding="utf-8") as f:
        preds = [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(d, "summary.json"), encoding="utf-8") as f:
        return preds, json.load(f)


def main():
    a_run, b_run = sys.argv[1], sys.argv[2]
    pa, sa = load(a_run)
    pb, sb = load(b_run)
    diffs, tol = [], {}
    if [p["id"] for p in pa] != [p["id"] for p in pb]:
        diffs.append("image id list or order differs")
    for m in METHODS + ["label", "region"]:
        same = sum(x[m] == y[m] for x, y in zip(pa, pb)) / max(len(pa), 1)
        tol[f"predictions.{m}.identical_share"] = same
        if same < (1.0 if m in ("label", "region") else AGREE_MIN):
            diffs.append(f"{m}: {same:.4f} identical")
    gap = abs(sa["primary_correct_minus_shuffled"]["diff"] - sb["primary_correct_minus_shuffled"]["diff"])
    tol["primary_diff_abs_gap"] = gap
    if gap > PRIMARY_TOL:
        diffs.append(f"primary difference gap {gap:.5f}")
    for path in (("tables",), ("primary_correct_minus_shuffled",), ("baseline_cip_llm_minus_default",), ("secondary_by_region",)):
        if sa[path[0]] != sb[path[0]]:
            diffs.append(f"{path[0]} not bit-identical (informational; tolerance rule above governs)")
    feat_old = os.path.join(PKG, "private", "data", "rn50-cohort-image-features.eval-1.npy")
    feat_new = os.path.join(PKG, "private", "data", "rn50-cohort-image-features.npy")
    if os.path.exists(feat_old) and os.path.exists(feat_new):
        tol["image_features_max_abs_diff"] = float(np.abs(np.load(feat_old) - np.load(feat_new)).max())
    hard = [d for d in diffs if "informational" not in d]
    out = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); python -B with "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, HF_HUB_OFFLINE=1; the image-feature cache "
                          "from the sealed run was moved aside so features were re-encoded; images re-read from disk",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
                        "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 HF_HUB_OFFLINE=1 environment/.venv/bin/python -B "
                        f"scripts/run_eval.py --run-name {b_run}",
                        f"environment/.venv/bin/python -B validate/compare_rerun.py {a_run} {b_run}"],
           "runs": [f"results/{a_run}", f"results/{b_run}"],
           "compared": [f"predictions.jsonl:{m}" for m in METHODS + ["label", "region"]] +
                       ["summary.json:primary_correct_minus_shuffled.diff", "summary.json:tables",
                        "summary.json:baseline_cip_llm_minus_default", "summary.json:secondary_by_region"],
           "excluded_fields": ["summary.json:seconds", "progress.jsonl timings", "fetch counts (images already on disk)"],
           "tolerances": {"rule": "PROTOCOL.md Rerun tolerance: predictions identical on at least 99.5% of images, "
                                  "primary difference within 0.1 points", "observed": tol},
           "matched": not hard, "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
