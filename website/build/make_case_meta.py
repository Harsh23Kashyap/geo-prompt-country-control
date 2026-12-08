"""One-time helper, run with the package's locked python: writes build/case-meta.json with each cohort image's
country, the swapped country the control used for it, and the 95 class names. Uses the sealed src/geoprobe.py
so the swap map is the exact one run_eval.py used (derangement of the countries, seed 0)."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
import geoprobe as g  # noqa: E402


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    names, _, _ = g.classes()
    countries = sorted({r["country"] for r in g.images("all")})
    swap = g.derangement(countries, seed=0)
    country_of = {r["id"]: r["country"] for r in g.images("cohort")}
    out = {"class_names": names, "swap": swap, "country_of": country_of,
           "sources": {"src/geoprobe.py": sha(os.path.join(PKG, "src", "geoprobe.py")),
                       "private/upstream/dollar_street_test.csv": sha(os.path.join(PKG, "private", "upstream", "dollar_street_test.csv"))}}
    with open(os.path.join(os.path.dirname(__file__), "case-meta.json"), "w") as f:
        json.dump(out, f, indent=0, sort_keys=True)
    print(len(country_of), "images,", len(swap), "countries")


if __name__ == "__main__":
    main()
