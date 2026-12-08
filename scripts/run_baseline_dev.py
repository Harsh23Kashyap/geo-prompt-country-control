"""Pre-seal baseline on the development slice only: Table 1 RN50 methods plus the discriminating-power check."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
sys.path.insert(0, "../../toolkit")
import geoprobe as g  # noqa: E402
from prt import integrity  # noqa: E402

IMG_DIR = os.path.join(g.PKG, "private", "data", "images256")
MODEL_DIR = os.path.join(g.PKG, "private", "models")
OUT = os.path.join(g.PKG, "results", "baseline-dev")


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; refusing to overwrite")
    rows = g.images("dev")
    t0 = time.time()
    fetched = g.fetch_images(rows, IMG_DIR)
    t_fetch = time.time() - t0
    enc = g.Encoder(MODEL_DIR)
    feats = enc.images([os.path.join(IMG_DIR, r["id"] + ".png") for r in rows],
                       cache=os.path.join(g.PKG, "private", "data", "rn50-dev-image-features.npy"))
    countries = sorted({r["country"] for r in g.images("all")})
    sets = g.prompt_sets(countries)
    shuffle = g.derangement(countries, seed=0)
    preds, tables = {}, {}
    for m in ("default", "country_in_prompt", "country_llm", "country_in_prompt_llm"):
        preds[m] = g.predict(enc, feats, rows, sets, m)
        tables[m] = g.region_table(preds[m], rows)
    preds["shuffled_country_in_prompt_llm"] = g.predict(enc, feats, rows, sets, "country_in_prompt_llm", shuffle)
    tables["shuffled_country_in_prompt_llm"] = g.region_table(preds["shuffled_country_in_prompt_llm"], rows)
    label = [r["label"] for r in rows]
    boots = {
        "cip_llm_minus_default": g.paired_bootstrap(preds["country_in_prompt_llm"], preds["default"], label),
        "cip_llm_minus_shuffled": g.paired_bootstrap(preds["country_in_prompt_llm"], preds["shuffled_country_in_prompt_llm"], label),
    }
    os.makedirs(OUT)
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump({"n_images": len(rows), "fetched_now": fetched, "fetch_seconds": round(t_fetch, 1),
                   "total_seconds": round(time.time() - t0, 1), "tables": tables, "bootstrap": boots}, f, indent=1)
    with integrity.open_new(os.path.join(OUT, "predictions.jsonl")) as f:
        for i, r in enumerate(rows):
            f.write(json.dumps({"id": r["id"], "label": r["label"], **{m: int(p[i]) for m, p in preds.items()}}) + "\n")
    print(json.dumps({"tables": tables, "bootstrap": boots}, indent=1))


if __name__ == "__main__":
    main()
