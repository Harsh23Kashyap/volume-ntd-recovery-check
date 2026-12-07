"""Sealed evaluation run (PROTOCOL.md). Refuses to start unless the seal is intact; never overwrites a run."""
import json
import os
import sys
import time
import traceback
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(PKG))
HOME = os.path.expanduser("~")


def scrub(text):
    return text.replace(ROOT, "<root>").replace(HOME, "~")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import ntd_volume as nv  # noqa: E402
from prt import integrity  # noqa: E402

TRIALS = 39
# (pattern, density, restarts)
CELLS = (
    [("per_column", d, 1) for d in (0.70, 0.75, 0.80, 0.85, 0.90, 0.95)]
    + [("per_column", d, 10) for d in (0.80, 0.85)]
    + [("bernoulli", d, 1) for d in (0.70, 0.80)]
)


def seal_problems(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json missing"]
    with open(os.path.join(pkg, "results", "freeze.json")) as f:
        if "PROTOCOL.md" not in json.load(f).get("files", {}):
            return ["seal does not cover PROTOCOL.md"]
    return integrity.check_seal(pkg)


def summarize(rows):
    out = []
    for pattern, d, restarts in CELLS:
        cell = [r for r in rows if (r["pattern"], r["density"], r["restarts"]) == (pattern, d, restarts)]
        ok = [r for r in cell if "error" not in r]
        fails = [r for r in ok if not r["success"]]
        out.append({
            "pattern": pattern, "density": d, "restarts": restarts, "trials": len(cell),
            "errors": len(cell) - len(ok), "success": sum(r["success"] for r in ok),
            "success_max_abs": sum(r["success_max_abs"] for r in ok),
            "count_ok": sum(r["count_ok"] for r in ok), "failed": len(fails),
            "failed_with_larger_volume_than_truth": sum(
                any(e > t + 1e-9 for e, t in zip(r["logdet_est"], r["logdet_true"])) for r in fails),
            "zero_count_bound_bernoulli": nv.zero_bound(100, 10, d),
            "seconds": round(sum(r.get("seconds", 0.0) for r in cell), 3),
        })
    return out


def main(pkg=PKG, run_name="run-1"):
    problems = seal_problems(pkg)
    if problems:
        print(scrub("refusing to run: " + "; ".join(problems)), file=sys.stderr)
        return 2
    run_dir = os.path.join(pkg, "results", "extension", run_name)
    if os.path.exists(run_dir):
        print(f"refusing to overwrite {os.path.relpath(run_dir, pkg)}", file=sys.stderr)
        return 3
    started = time.time()
    rows = []
    trials_path = os.path.join(run_dir, "trials.jsonl")
    with integrity.open_new(trials_path) as f, integrity.open_new(os.path.join(run_dir, "progress.jsonl")) as prog:
        for pattern, d, restarts in CELLS:
            for t in range(TRIALS):
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    try:
                        r = nv.run_trial("eval", 100, 10, d, pattern, t, restarts=restarts)
                    except Exception as exc:
                        r = {"pattern": pattern, "density": d, "restarts": restarts, "trial": t,
                             "error": scrub(repr(exc)), "traceback": scrub(traceback.format_exc())}
                r["warnings"] = sorted({scrub(f"{w.category.__name__}: {w.message}") for w in caught})
                rows.append(r)
                f.write(json.dumps(r) + "\n")
                f.flush()
            prog.write(json.dumps({"cell": [pattern, d, restarts], "done": TRIALS,
                                   "elapsed_s": round(time.time() - started, 1)}) + "\n")
            prog.flush()
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summarize(rows), f, indent=1)
    rel = os.path.relpath(run_dir, pkg)
    with integrity.open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "run": rel, "seconds": round(time.time() - started, 1),
                   "outputs": [f"{rel}/trials.jsonl", f"{rel}/progress.jsonl", f"{rel}/summary.json"]}, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
