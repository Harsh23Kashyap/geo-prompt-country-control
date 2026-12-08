"""Independent validator for a sealed run directory (default results/eval-1).

Recomputes the cohort, labels, balanced accuracies and the paired bootstrap from the raw
predictions, the DollarStreet csv, the upstream class files and PROTOCOL.md. Does not import
the package's src/ or scripts/ code. Run with the locked environment's python (numpy needed):

    environment/.venv/bin/python -B validate/validate_eval.py [run-name] [--compare other-run]
"""
import copy
import csv
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(PKG, "private", "upstream", "dollar_street_test.csv")
CLS = os.path.join(PKG, "private", "upstream", "geo_knowledge_prompting_proj", "GeoKnowledgePrompting",
                   "aux_data", "dollarstreet")
METHODS = ["default", "country_in_prompt", "country_llm", "country_in_prompt_llm", "shuffled"]
REGION = {"eu": "Europe", "af": "Africa", "as": "Asia", "am": "Americas"}
# PROTOCOL.md, Evaluation cohort and Data sections
EXPECT_COUNTS = {"as": 751, "am": 341, "af": 321, "eu": 251}
EXPECT_N, EXPECT_CLASSES, N_CLASSES = 1664, 54, 95
CSV_SHA_PREFIX, CSV_SHA_SUFFIX = "02bf5ee4", "b680c5"
MARGIN, DISCORDANT_FLOOR = 0.015, 60
CI_TOL = 0.003  # bootstrap CI and SE: same method and seed, draw order may differ, so 0.3 points


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def lines(name):
    with open(os.path.join(CLS, name), encoding="utf-8") as f:
        return [x.strip() for x in f if x.strip()]


def residue(image_id):
    return int(hashlib.sha256(image_id.encode()).hexdigest(), 16) % 10


def expected_cohort():
    """Single-label images (topics mapping to exactly one of the 95 classes), residues 1 to 6, csv order."""
    names = lines("new_obj_classes_in_official_dollar_street.txt")
    topic_to_class = dict(zip(lines("orig_obj_classes_in_official_dollar_street.txt"),
                              lines("mapping_obj_classes_in_official_dollar_street.txt")))
    index = {n: i for i, n in enumerate(names)}
    rows = []
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cs = {topic_to_class[t] for t in json.loads(r["topics"]) if t in topic_to_class}
            if len(cs) == 1 and 1 <= residue(r["id"]) <= 6:
                rows.append({"id": r["id"], "label": index[cs.pop()], "region": r["region.id"]})
    return rows, len(names)


def bal_acc(pred, label):
    """Paper metric: mean over the classes present of per-class top-1 recall."""
    return float(np.mean([np.mean(pred[label == c] == c) for c in np.unique(label)]))


def bootstrap(a, b, label, n_boot=10000, seed=0):
    """PROTOCOL.md Analysis plan: paired, images resampled within each class, percentile 95% CI."""
    rng = np.random.default_rng(seed)
    classes = np.unique(label)
    members = [np.flatnonzero(label == c) for c in classes]
    da, db = np.empty(n_boot), np.empty(n_boot)
    hit_a, hit_b = (a == label).astype(float), (b == label).astype(float)
    for i in range(n_boot):
        ra, rb = [], []
        for m in members:
            pick = m[rng.integers(0, len(m), len(m))]
            ra.append(hit_a[pick].mean()); rb.append(hit_b[pick].mean())
        da[i], db[i] = np.mean(ra), np.mean(rb)
    d = da - db
    lo, hi = np.percentile(d, [2.5, 97.5])
    return {"diff": bal_acc(a, label) - bal_acc(b, label), "ci95": [float(lo), float(hi)],
            "se": float(d.std(ddof=1)),
            "discordant_a_right": int(((a == label) & (b != label)).sum()),
            "discordant_b_right": int(((a != label) & (b == label)).sum())}


def close(x, y, tol):
    return abs(x - y) <= tol


def validate(preds, summary, expected, n_classes, n_boot=10000):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    ids = [p["id"] for p in preds]
    exp_ids = [e["id"] for e in expected]
    add("row count", len(preds) == EXPECT_N == summary.get("n_images"), f"{len(preds)} rows, summary {summary.get('n_images')}, protocol {EXPECT_N}")
    add("no duplicate ids", len(set(ids)) == len(ids), f"{len(set(ids))} unique of {len(ids)}")
    add("membership equals cohort rule", set(ids) == set(exp_ids),
        f"{len(set(ids) - set(exp_ids))} extra, {len(set(exp_ids) - set(ids))} missing")
    add("order equals csv order", ids == exp_ids, "row order must follow the csv")
    add("no dev-slice or residue 7-9 ids", all(1 <= residue(i) <= 6 for i in ids))
    by_id = {e["id"]: e for e in expected}
    bad_lab = sum(1 for p in preds if p["id"] in by_id and p["label"] != by_id[p["id"]]["label"])
    bad_reg = sum(1 for p in preds if p["id"] in by_id and p["region"] != by_id[p["id"]]["region"])
    add("labels match class mapping", bad_lab == 0, f"{bad_lab} mismatches")
    add("regions match csv", bad_reg == 0, f"{bad_reg} mismatches")
    counts = {k: sum(1 for p in preds if p["region"] == k) for k in EXPECT_COUNTS}
    add("region counts match protocol", counts == EXPECT_COUNTS, counts)
    label = np.array([p["label"] for p in preds])
    add("class count matches protocol", len(np.unique(label)) == EXPECT_CLASSES, f"{len(np.unique(label))} classes")
    P = {m: np.array([p[m] for p in preds]) for m in METHODS}
    add("predictions in 0..94", all(((v >= 0) & (v < n_classes)).all() for v in P.values()))
    region = np.array([p["region"] for p in preds])

    worst = 0.0
    for m in METHODS:
        for k, rname in REGION.items():
            mask = region == k
            worst = max(worst, abs(bal_acc(P[m][mask], label[mask]) - summary["tables"][m][rname]))
        worst = max(worst, abs(bal_acc(P[m], label) - summary["tables"][m]["Total"]))
    add("Table 1 balanced accuracies (5 methods x 5 cells)", worst < 1e-9, f"max abs diff {worst:.2e}")

    rec = {}
    for key, a, b, mask in (("primary_correct_minus_shuffled", "country_in_prompt_llm", "shuffled", None),
                            ("baseline_cip_llm_minus_default", "country_in_prompt_llm", "default", None),
                            ("Africa", "country_in_prompt_llm", "shuffled", region == "af"),
                            ("Asia", "country_in_prompt_llm", "shuffled", region == "as")):
        sel = slice(None) if mask is None else mask
        r = bootstrap(P[a][sel], P[b][sel], label[sel], n_boot=n_boot)
        rep = summary[key] if mask is None else summary["secondary_by_region"][key]
        rec[key] = r
        add(f"{key}: point difference", close(r["diff"], rep["diff"], 1e-9), f"{r['diff']:.6f} vs {rep['diff']:.6f}")
        add(f"{key}: discordant counts", (r["discordant_a_right"], r["discordant_b_right"]) == (rep["discordant_a_right"], rep["discordant_b_right"]),
            f"{r['discordant_a_right']}/{r['discordant_b_right']} vs {rep['discordant_a_right']}/{rep['discordant_b_right']}")
        add(f"{key}: CI and SE within {CI_TOL}", all(close(x, y, CI_TOL) for x, y in zip(r["ci95"] + [r["se"]], rep["ci95"] + [rep["se"]])),
            f"ci {[round(x, 4) for x in r['ci95']]} se {r['se']:.4f} vs ci {[round(x, 4) for x in rep['ci95']]} se {rep['se']:.4f}")
    p = rec["primary_correct_minus_shuffled"]
    lo, hi = p["ci95"]
    disc = p["discordant_a_right"] + p["discordant_b_right"]
    if disc < DISCORDANT_FLOOR:
        verdict = "inconclusive"
    elif lo > 0:
        verdict = "country knowledge"
    elif -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    add("discordant floor", disc >= DISCORDANT_FLOOR, f"{disc} discordant, floor {DISCORDANT_FLOOR}")
    return checks, rec, verdict


def load(run):
    d = os.path.join(PKG, "results", run)
    with open(os.path.join(d, "predictions.jsonl"), encoding="utf-8") as f:
        preds = [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(d, "summary.json"), encoding="utf-8") as f:
        summary = json.load(f)
    return preds, summary


def main():
    args = sys.argv[1:]
    run = args[0] if args and not args[0].startswith("--") else "eval-1"
    expected, n_classes = expected_cohort()
    preds, summary = load(run)
    checks, rec, verdict = validate(preds, summary, expected, n_classes)
    csv_sha = sha(CSV)
    checks.insert(0, {"name": "csv sha256 matches PROTOCOL.md", "ok": csv_sha.startswith(CSV_SHA_PREFIX) and csv_sha.endswith(CSV_SHA_SUFFIX), "detail": csv_sha})
    with open(os.path.join(PKG, "results", "freeze.json"), encoding="utf-8") as f:
        seal = json.load(f)["files"]
    bad = [p for p, h in seal.items() if sha(os.path.join(PKG, p)) != h]
    checks.insert(1, {"name": "sealed files unchanged", "ok": not bad, "detail": f"{len(seal) - len(bad)} of {len(seal)} match"})

    corruptions = []

    def corrupt(name, fp, fs):
        cp, cs = copy.deepcopy(preds), copy.deepcopy(summary)
        fp(cp); fs(cs)
        c, _, _ = validate(cp, cs, expected, n_classes, n_boot=200)
        failed = [x["name"] for x in c if not x["ok"]]
        corruptions.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})

    def swap(cp):
        cp[0], cp[1] = cp[1], cp[0]

    def member(cp):
        cp.pop(5)

    def flip(cp):
        cp[3]["label"] = (cp[3]["label"] + 1) % n_classes

    def pred_change(cp):
        i = next(j for j, x in enumerate(cp) if x["shuffled"] == x["label"])
        cp[i]["shuffled"] = (cp[i]["shuffled"] + 1) % n_classes

    def score(cs):
        cs["primary_correct_minus_shuffled"]["diff"] += 0.001

    noop = lambda _: None  # noqa: E731
    corrupt("reorder two prediction rows", swap, noop)
    corrupt("reported primary score changed by 0.1 points", noop, score)
    corrupt("membership change: one cohort image dropped", member, noop)
    corrupt("label flip on one image", flip, noop)
    corrupt("one shuffled-control prediction changed", pred_change, noop)

    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corruptions)
    out = {"validator": "validate/validate_eval.py",
           "inputs": {os.path.relpath(p, PKG): sha(p) for p in (
               os.path.join(PKG, "results", run, "predictions.jsonl"), os.path.join(PKG, "results", run, "summary.json"),
               os.path.join(PKG, "PROTOCOL.md"), CSV)},
           "passed": passed, "checks": checks, "corruption_tests": corruptions,
           "recomputed": {"primary_endpoint": rec["primary_correct_minus_shuffled"]["diff"],
                          "primary": rec["primary_correct_minus_shuffled"],
                          "baseline_cip_llm_minus_default": rec["baseline_cip_llm_minus_default"],
                          "secondary_by_region": {k: rec[k] for k in ("Africa", "Asia")},
                          "verdict": verdict},
           "not_checked": ["derangement map (country per image is not in the outputs; covered by the sealed unit tests)",
                           "image pixels and CLIP scores (outputs hold argmax predictions only)"]}
    if "--dry" not in args:
        with open(os.path.join(PKG, "results", f"{run}-validation.json"), "x", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(c["rejected"] for c in corruptions), "of": len(corruptions),
                      "verdict": verdict, "primary": rec["primary_correct_minus_shuffled"]}, indent=1))


if __name__ == "__main__":
    main()
