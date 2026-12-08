"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_data  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    fresh = project_data.build()
    problems = [f"field {k} differs from a fresh projection of results/ and claims.json"
                for k in sorted(set(shipped) | set(fresh)) if shipped.get(k) != fresh.get(k)]
    sides = [c["right_side"] for c in shipped.get("cases", [])]
    expect = (shipped["claims"] and {c["id"]: c for c in shipped["claims"]}["C3"]["display_values"])
    if (len(sides), sides.count("correct"), sides.count("swapped")) != (int(expect[0]), int(expect[2]), int(expect[3])):
        problems.append("case counts do not match claim C3")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
