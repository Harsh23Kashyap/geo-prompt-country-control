"""Accept a note exported from the image bench only if it matches the shipped data exactly.

usage: python3 tools/check_export.py <note.json> [data.json]   (data.json defaults to dist/data.json)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def check(note, data):
    problems = []
    if note.get("schema") != 1:
        problems.append("schema is not 1")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the shipped data")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    missing = [c for c in note.get("claim_ids", []) if c not in known]
    if missing or not note.get("claim_ids"):
        problems.append(f"claim ids missing or unknown: {missing}")
    cases = {c["id"]: c for c in data["cases"]}
    images = note.get("images")
    if not isinstance(images, list) or not images:
        problems.append("no images in the note")
    else:
        for img in images:
            if cases.get(img.get("id")) != img:
                problems.append(f"image {img.get('id')} differs from the shipped data")
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    note = json.load(open(sys.argv[1]))
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")))
    problems = check(note, data)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else f"PASS ({len(note.get('images', []))} images)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
