"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"] or src["label"] != c["label"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "run-1", "trials.jsonl"))]
    by_key = {(r["density"], r["trial"], r["restarts"]): r for r in rows if r["pattern"] == "per_column"}
    if len(data["trials"]) != len(by_key):
        problems.append(f"trial count {len(data['trials'])} != {len(by_key)}")
    for t in data["trials"]:
        src = by_key.get((t["density"], t["trial"], t["restarts"]))
        if src is None or any(src[k] != v for k, v in t.items()):
            problems.append(f"trial {t['density']}/{t['trial']}/{t['restarts']} differs from trials.jsonl")
    cells = {(c["density"], c["restarts"]): c for c in json.load(open(os.path.join(PKG, "results", "extension-analysis-run-1.json")))["cells"] if c["pattern"] == "per_column"}
    for c in data["cells"]:
        src = cells.get((c["density"], c["restarts"]))
        if src is None or any(src[k] != v for k, v in c.items()):
            problems.append(f"cell {c['density']}/{c['restarts']} differs from the analysis")
    fig3 = json.load(open(os.path.join(PKG, "results", "extension-analysis-run-1.json")))["paper_fig3_per_column"]
    for p in data["paper_fig3"]:
        if fig3.get(p["density"], {}).get("paper") != p["reading"]:
            problems.append(f"paper reading at {p['density']} differs from the analysis")
    for (d, r), c in cells.items():
        n = sum(1 for t in data["trials"] if t["density"] == d and t["restarts"] == r and t["success"])
        if n != c["success"]:
            problems.append(f"cell {d}/{r}: {n} projected successes != {c['success']}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
