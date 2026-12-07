"""Clean rerun of the sealed evaluation into results/rerun/<run name>, default run-1 (stage 11).

Usage: rerun_clean.py [run name]. run-1 was interrupted after 291 of 390 rows; run-2 is the complete rerun.

Runs every cell of scripts/run_extension.py (all 6 single-start densities, the 10-restart control and
the bernoulli arm, 39 trials each) through the same trial function, in the same locked environment.
Launch it with `python -B` and PYTHONDONTWRITEBYTECODE=1 plus PYTHONPYCACHEPREFIX set to a folder that
does not exist, so no bytecode is written and no existing __pycache__ file is read.
The sealed runner is not edited: its main() also writes results/extension-run.json, which already
exists, so this script repeats main()'s trial loop and reuses the runner's cells, trial count,
seal check, error handling and summary function.
"""
import importlib.util
import json
import os
import sys
import time
import traceback
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import run_extension as rx  # noqa: E402
from prt import integrity  # noqa: E402

nv = rx.nv


def main(run_name="run-1"):
    problems = rx.seal_problems(PKG)
    if problems:
        print(rx.scrub("refusing to run: " + "; ".join(problems)), file=sys.stderr)
        return 2
    run_dir = os.path.join(PKG, "results", "rerun", run_name)
    if os.path.exists(run_dir):
        print(f"refusing to overwrite {os.path.relpath(run_dir, PKG)}", file=sys.stderr)
        return 3
    started = time.time()
    rows = []
    with integrity.open_new(os.path.join(run_dir, "trials.jsonl")) as f, \
            integrity.open_new(os.path.join(run_dir, "progress.jsonl")) as prog:
        for pattern, d, restarts in rx.CELLS:
            for t in range(rx.TRIALS):
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    try:
                        r = nv.run_trial("eval", 100, 10, d, pattern, t, restarts=restarts)
                    except Exception as exc:
                        r = {"pattern": pattern, "density": d, "restarts": restarts, "trial": t,
                             "error": rx.scrub(repr(exc)), "traceback": rx.scrub(traceback.format_exc())}
                r["warnings"] = sorted({rx.scrub(f"{w.category.__name__}: {w.message}") for w in caught})
                rows.append(r)
                f.write(json.dumps(r) + "\n")
                f.flush()
            prog.write(json.dumps({"cell": [pattern, d, restarts], "done": rx.TRIALS,
                                   "elapsed_s": round(time.time() - started, 1)}) + "\n")
            prog.flush()
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(rx.summarize(rows), f, indent=1)
    import numpy
    import scipy
    prefix = sys.pycache_prefix
    env = {
        "python": sys.version.split()[0],
        "numpy": numpy.__version__,
        "scipy": scipy.__version__,
        "dont_write_bytecode": bool(sys.flags.dont_write_bytecode),
        "pycache_prefix_set": prefix is not None,
        "pycache_prefix_dir_exists_after_run": bool(prefix) and os.path.exists(prefix),
        "producer_loaded_from_source": all(
            importlib.util.find_spec(m).origin.endswith(".py") for m in ("ntd_volume", "run_extension")),
        "seconds": round(time.time() - started, 1),
        "rows": len(rows),
    }
    with integrity.open_new(os.path.join(run_dir, "environment.json")) as f:
        json.dump(env, f, indent=1)
    print(json.dumps(env))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
