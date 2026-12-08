"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "public", "data.json")
METHODS = ["default", "country_in_prompt", "country_llm", "country_in_prompt_llm", "shuffled"]
REGION = {"eu": "Europe", "af": "Africa", "as": "Asia", "am": "Americas"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_validated():
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    meta = json.load(open(os.path.join(HERE, "case-meta.json")))
    for rel, digest in meta["sources"].items():
        assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after case-meta.json was written"
    preds = [json.loads(l) for l in open(os.path.join(PKG, "results", "eval-1", "predictions.jsonl"))]
    summary = json.load(open(os.path.join(PKG, "results", "eval-1", "summary.json")))
    return preds, summary, meta


def cases(preds, meta):
    """The images where exactly one of correct-country and swapped-country prompts was right, in csv order."""
    names = meta["class_names"]
    out = []
    for p in preds:
        a, b = p["country_in_prompt_llm"] == p["label"], p["shuffled"] == p["label"]
        if a == b:
            continue
        country = meta["country_of"][p["id"]]
        out.append({"id": p["id"], "region": REGION[p["region"]], "country": country, "swapped_country": meta["swap"][country],
                    "label": names[p["label"]], "right_side": "correct" if a else "swapped",
                    "pred": {m: names[p[m]] for m in METHODS}})
    return out


def build():
    preds, summary, meta = load_validated()
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    totals = {m: round(summary["tables"][m]["Total"] * 100, 1) for m in METHODS}
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "totals": totals, "n_images": summary["n_images"], "cases": cases(preds, meta)}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
