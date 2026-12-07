"""Analysis of one sealed extension run, as PROTOCOL.md's Analysis plan defines it.

python scripts/analyze_extension.py [run-1]  writes results/extension-analysis-run-1.json and never overwrites it.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

Z = 1.959963984540054
TRIALS = 39
K = 10
I = 100
MODES = 3
VOLUME_MARGIN = 1e-9
PAPER_FIG3 = {0.7: "1.0", 0.75: "1.0", 0.8: "1.0", 0.85: "1.0", 0.9: "about 0.98", 0.95: "0"}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def wilson(x, n):
    if n == 0:
        return None, None
    p = x / n
    den = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / den
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return [round(center - half, 4), round(center + half, 4)], round(half, 4)


def zero_bound(density):
    q = 1.0 - density
    below = sum(math.comb(I, j) * q ** j * (1 - q) ** (I - j) for j in range(K - 1))
    return (1.0 - below) ** (MODES * K)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def larger_volume(r):
    return any(e > t + VOLUME_MARGIN for e, t in zip(r["logdet_est"], r["logdet_true"]))


def cell_rows(rows, pattern, density, restarts):
    return [r for r in rows if (r["pattern"], r["density"], r["restarts"]) == (pattern, density, restarts)]


def describe(rows, pattern, density, restarts):
    cell = cell_rows(rows, pattern, density, restarts)
    ok = [r for r in cell if "error" not in r]
    x = sum(r["success"] for r in ok)
    ci, half = wilson(x, len(ok))
    succ = [r for r in ok if r["success"]]
    fail = [r for r in ok if not r["success"]]
    sweeps = [s for r in ok for s in r["sweeps"]]
    secs = [r["seconds"] for r in ok]
    return {
        "pattern": pattern, "density": density, "restarts": restarts, "trials": len(cell),
        "errors": len(cell) - len(ok), "cell_failed_by_errors": len(cell) - len(ok) >= 2,
        "success": x, "scored": len(ok), "proportion": round(x / len(ok), 4) if ok else None,
        "wilson95": ci, "wilson95_half_width": half,
        "success_errors_as_failures": f"{x} of {len(cell)}",
        "success_max_abs": sum(r["success_max_abs"] for r in ok),
        "rules_disagree": sum(r["success"] != r["success_max_abs"] for r in ok),
        "count_ok": sum(r["count_ok"] for r in ok),
        "vertex_property_holds": sum(min(r["est_near_zero_min"]) >= K - 1 for r in ok),
        "failed": len(fail), "failed_with_larger_volume_than_truth": sum(larger_volume(r) for r in fail),
        "largest_error_among_successes": max((max(r["rel_fro"]) for r in succ), default=None),
        "smallest_worst_mode_error_among_failures": min((max(r["rel_fro"]) for r in fail), default=None),
        "sweeps_per_factor_mean": round(sum(sweeps) / len(sweeps), 2) if sweeps else None,
        "sweeps_per_factor_max": max(sweeps, default=None),
        "seconds_per_trial_mean": round(sum(secs) / len(secs), 3) if secs else None,
        "seconds_per_trial_max": max(secs, default=None),
        "rows_with_warnings": sum(bool(r.get("warnings")) for r in cell),
    }


def restart_pairs(rows, density):
    single = {r["trial"]: r for r in cell_rows(rows, "per_column", density, 1) if "error" not in r}
    multi = {r["trial"]: r for r in cell_rows(rows, "per_column", density, 10) if "error" not in r}
    paired = sorted(set(single) & set(multi))
    b = sum(multi[t]["success"] and not single[t]["success"] for t in paired)
    c = sum(single[t]["success"] and not multi[t]["success"] for t in paired)
    diff = (sum(multi[t]["success"] for t in paired) - sum(single[t]["success"] for t in paired)) / len(paired) if paired else None
    return {
        "density": density, "pairs": len(paired), "single_start_success": sum(single[t]["success"] for t in paired),
        "restart_success": sum(multi[t]["success"] for t in paired),
        "discordant_restart_only": b, "discordant_single_only": c,
        "paired_difference": round(diff, 4) if diff is not None else None,
        "mcnemar_exact_two_sided_p": round(mcnemar_exact(b, c), 6),
        "within_equivalence_margin_0.10": diff is not None and abs(diff) <= 0.10,
        "restart_effect_claimable": (b + c) >= 6 and min(b, c) == 0 and mcnemar_exact(b, c) < 0.05,
        "restart_wins_by_rule": diff is not None and diff > 0.10 and b >= 6 and c == 0,
    }


def main(run_name="run-1"):
    run_dir = os.path.join(PKG, "results", "extension", run_name)
    with open(os.path.join(run_dir, "trials.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(run_dir, "summary.json")) as f:
        runner_summary = json.load(f)

    cells = [describe(rows, s["pattern"], s["density"], s["restarts"]) for s in runner_summary]
    summary_matches = all(
        (c["trials"], c["errors"], c["success"], c["failed_with_larger_volume_than_truth"])
        == (s["trials"], s["errors"], s["success"], s["failed_with_larger_volume_than_truth"])
        for c, s in zip(cells, runner_summary))
    by = {(c["pattern"], c["density"], c["restarts"]): c for c in cells}

    p70, p80, p85 = by[("per_column", 0.7, 1)], by[("per_column", 0.8, 1)], by[("per_column", 0.85, 1)]
    primary = {
        "cell": "per_column, density 0.80, 1 start", "success": p80["success"], "out_of": TRIALS,
        "errors": p80["errors"], "wilson95": p80["wilson95"],
        "target_at_most_4_of_39": p80["success"] <= 4 and p80["errors"] == 0,
        "companion_at_least_35_of_39_at_0.70": p70["success"] >= 35 and p70["errors"] == 0,
        "paper_fig3_at_0.80": PAPER_FIG3[0.8],
    }
    primary["target_met"] = primary["target_at_most_4_of_39"] and primary["companion_at_least_35_of_39_at_0.70"]

    fails = [r for r in rows if r["pattern"] == "per_column" and r["restarts"] == 1 and r["density"] >= 0.8
             and "error" not in r and not r["success"]]
    share = sum(larger_volume(r) for r in fails) / len(fails) if fails else None
    certificate = {"failed_trials": len(fails), "with_larger_volume_than_truth": sum(larger_volume(r) for r in fails),
                   "share": round(share, 4) if share is not None else None}

    restarts = [restart_pairs(rows, d) for d in (0.8, 0.85)]

    part1 = (p70["proportion"] is not None and p70["proportion"] >= 0.90
             and p80["proportion"] is not None and p80["proportion"] <= 0.10)
    part2 = share is not None and share >= 0.90
    part3 = all(r["within_equivalence_margin_0.10"] for r in restarts)
    holds = {
        "supported": part1 and part2 and part3,
        "optimizer_not_criterion": (share is not None and share < 0.50) or any(r["restart_wins_by_rule"] for r in restarts),
        "paper_curve_holds": p80["success"] >= 35 and p85["success"] >= 35,
    }
    primary_inconclusive = 5 <= p80["success"] <= 34 or p80["errors"] >= 2
    named = [k for k, v in holds.items() if v]
    outcome = named[0] if len(named) == 1 and not primary_inconclusive else "inconclusive"

    bernoulli = []
    for d in (0.7, 0.8):
        c = by[("bernoulli", d, 1)]
        bound = zero_bound(d)
        bernoulli.append({
            "density": d, "proportion": c["proportion"], "wilson95_half_width": c["wilson95_half_width"],
            "count_rule_bound": round(bound, 8),
            "above_bound_by_more_than_half_width": c["proportion"] is not None and c["proportion"] - bound > c["wilson95_half_width"],
        })

    record = {
        "run": os.path.relpath(run_dir, PKG),
        "inputs_sha256": {"trials.jsonl": sha256(os.path.join(run_dir, "trials.jsonl")),
                          "summary.json": sha256(os.path.join(run_dir, "summary.json"))},
        "rows": len(rows), "error_rows": sum("error" in r for r in rows),
        "recomputed_counts_match_runner_summary": summary_matches,
        "primary": primary,
        "hypothesis_parts": {"success_0.70_at_least_0.90_and_0.80_at_most_0.10": part1,
                             "certificate_share_at_least_0.90": part2,
                             "restarts_change_success_by_at_most_0.10": part3},
        "outcomes_that_hold": holds, "primary_inconclusive_rule": primary_inconclusive, "outcome": outcome,
        "certificate": certificate, "restart_control": restarts, "bernoulli_check": bernoulli,
        "paper_fig3_per_column": {str(d): {"ours": f"{by[('per_column', d, 1)]['success']} of {TRIALS}",
                                           "paper": PAPER_FIG3[d]} for d in (0.7, 0.75, 0.8, 0.85, 0.9, 0.95)},
        "cells": cells,
    }
    out = os.path.join(PKG, "results", f"extension-analysis-{run_name}.json")
    with integrity.open_new(out) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({k: record[k] for k in ("primary", "hypothesis_parts", "outcome", "certificate")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
