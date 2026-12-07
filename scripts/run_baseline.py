"""Development-slice baseline for Fig. 3. Writes results/baseline/ once; refuses to overwrite."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import ntd_volume as nv  # noqa: E402
from prt import integrity  # noqa: E402

CELLS = [("per_column", d) for d in (0.50, 0.70, 0.80, 0.85, 0.90, 0.95)] + [("bernoulli", d) for d in (0.85, 0.90)]
TRIALS = 5


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    rows = []
    with integrity.open_new(os.path.join(out_dir, "dev-trials.jsonl")) as f:
        for pattern, d in CELLS:
            for t in range(TRIALS):
                r = nv.run_trial("dev", 100, 10, d, pattern, t)
                rows.append(r)
                f.write(json.dumps(r) + "\n")
                f.flush()
    summary = []
    for pattern, d in CELLS:
        cell = [r for r in rows if r["pattern"] == pattern and r["density"] == d]
        fails = [r for r in cell if not r["success"]]
        summary.append({
            "pattern": pattern, "density": d, "trials": len(cell),
            "success": sum(r["success"] for r in cell),
            "success_max_abs": sum(r["success_max_abs"] for r in cell),
            "count_ok": sum(r["count_ok"] for r in cell),
            "failed_with_larger_volume_than_truth": sum(
                any(e > t + 1e-9 for e, t in zip(r["logdet_est"], r["logdet_true"])) for r in fails),
            "zero_count_bound_bernoulli": round(nv.zero_bound(100, 10, d), 4),
            "mean_seconds": round(sum(r["seconds"] for r in cell) / len(cell), 3),
        })
    with integrity.open_new(os.path.join(out_dir, "dev-summary.json")) as f:
        json.dump(summary, f, indent=1)
    for s in summary:
        print(json.dumps(s))


if __name__ == "__main__":
    main()
