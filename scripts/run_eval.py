"""Sealed run: correct-country against shuffled-country CountryInPrompt+LLM on the evaluation cohort (RN50)."""
import argparse
import json
import os
import sys
import time

PKG_DEFAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG_DEFAULT, "src"))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

METHODS = ("default", "country_in_prompt", "country_llm", "country_in_prompt_llm")


def seal_problems(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal at results/freeze.json"]
    return integrity.check_seal(pkg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", default=PKG_DEFAULT)
    ap.add_argument("--run-name", default="eval-1")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    problems = seal_problems(a.package)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    if a.check_only:
        print("seal ok")
        return
    import geoprobe as g
    out = os.path.join(a.package, "results", a.run_name)
    if os.path.exists(out):
        sys.exit(f"{out} exists; refusing to overwrite")
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    img_dir = os.path.join(a.package, "private", "data", "images256")
    rows = g.images("cohort")
    t0 = time.time()
    n = g.fetch_images(rows, img_dir)
    integrity.append_progress(progress, {"step": "fetch", "fetched": n, "seconds": round(time.time() - t0, 1)})
    enc = g.Encoder(os.path.join(a.package, "private", "models"))
    feats = enc.images([os.path.join(img_dir, r["id"] + ".png") for r in rows],
                       cache=os.path.join(img_dir, os.pardir, "rn50-cohort-image-features.npy"))
    integrity.append_progress(progress, {"step": "image_features", "n": len(rows), "seconds": round(time.time() - t0, 1)})
    countries = sorted({r["country"] for r in g.images("all")})
    sets = g.prompt_sets(countries)
    preds = {}
    for m in METHODS:
        preds[m] = g.predict(enc, feats, rows, sets, m)
        integrity.append_progress(progress, {"step": m, "seconds": round(time.time() - t0, 1)})
    preds["shuffled"] = g.predict(enc, feats, rows, sets, "country_in_prompt_llm", g.derangement(countries, seed=0))
    integrity.append_progress(progress, {"step": "shuffled", "seconds": round(time.time() - t0, 1)})
    label = [r["label"] for r in rows]
    region = [r["region"] for r in rows]
    summary = {
        "n_images": len(rows),
        "tables": {m: g.region_table(p, rows) for m, p in preds.items()},
        "primary_correct_minus_shuffled": g.paired_bootstrap(preds["country_in_prompt_llm"], preds["shuffled"], label, n_boot=10000, seed=0),
        "baseline_cip_llm_minus_default": g.paired_bootstrap(preds["country_in_prompt_llm"], preds["default"], label, n_boot=10000, seed=0),
        "secondary_by_region": {},
        "seconds": round(time.time() - t0, 1),
    }
    import numpy as np
    for k in ("af", "as"):
        mask = np.array(region) == k
        summary["secondary_by_region"][g.REGIONS[k]] = g.paired_bootstrap(
            np.array(preds["country_in_prompt_llm"])[mask], np.array(preds["shuffled"])[mask], np.array(label)[mask],
            n_boot=10000, seed=0)
    with integrity.open_new(os.path.join(out, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    with integrity.open_new(os.path.join(out, "predictions.jsonl")) as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({"id": r["id"], "label": r["label"], "region": r["region"],
                                **{m: int(p[i]) for m, p in preds.items()}}) + "\n")
    print(json.dumps(summary["primary_correct_minus_shuffled"]))


if __name__ == "__main__":
    main()
