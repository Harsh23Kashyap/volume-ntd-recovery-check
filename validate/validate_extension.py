"""Independent validator for the sealed evaluation (stage 10).

Reads only raw outputs and records: results/extension/run-1/{trials,progress}.jsonl, summary.json,
results/extension-analysis-run-1.json, results/extension-run.json, results/extension-run.runner.json,
results/freeze.json, the run-1 receipt and PROTOCOL.md. Standard library only; it does not import the
producer code in src/ or scripts/. Definitions come from PROTOCOL.md and the paper (success = every
factor's relative Frobenius error after matching below 1e-5).

Usage: python3 validate/validate_extension.py [out]   (default results/extension-validation.json)
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys
from statistics import NormalDist

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension/run-1"
THRESH = 1e-5          # success rule (paper, PROTOCOL.md Primary endpoint)
VOL_MARGIN = 1e-9      # certificate rule (PROTOCOL.md Analysis plan)
NEAR_ZERO_MIN = 9      # count rule and vertex property
TRIALS = 39
CELLS = ([("per_column", d, 1) for d in (0.7, 0.75, 0.8, 0.85, 0.9, 0.95)]
         + [("per_column", d, 10) for d in (0.8, 0.85)]
         + [("bernoulli", d, 1) for d in (0.7, 0.8)])
PRIMARY = ("per_column", 0.8, 1)
Z = NormalDist().inv_cdf(0.975)
HASH_CHECKS = {"seal_hashes", "analysis_input_hashes", "runner_record_hash"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return f.read()


def load(run=RUN):
    raw = {k: read(f"{run}/{k}") for k in ("trials.jsonl", "progress.jsonl", "summary.json")}
    for rel in ("results/extension-analysis-run-1.json", "results/extension-run.json",
                "results/extension-run.runner.json", "results/freeze.json", "PROTOCOL.md"):
        raw[rel] = read(rel)
    raw["receipt"] = gzip.decompress(read("results/receipts/extension-run-1.json.gz"))
    raw["sealed_files"] = {p: read(p) for p in json.loads(raw["results/freeze.json"])["files"]}
    return raw


def wilson(s, n):
    p = s / n
    den = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / den
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return centre - half, centre + half


def zero_bound(density, rows=100, cols=30):
    q = 1 - density
    below = sum(math.comb(rows, k) * q ** k * (1 - q) ** (rows - k) for k in range(NEAR_ZERO_MIN))
    return (1 - below) ** cols


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def key(r):
    return (r.get("pattern"), r.get("density"), r.get("restarts"))


def ok_rows(rows, cell):
    return [r for r in rows if key(r) == cell and "error" not in r]


def success(r):
    return all(e < THRESH for e in r["rel_fro"])


def larger_volume(r):
    return any(e > t + VOL_MARGIN for e, t in zip(r["logdet_est"], r["logdet_true"]))


def recompute(rows):
    """Every count and estimate from raw trial rows, by the protocol's definitions."""
    cells = []
    for cell in CELLS:
        allr = [r for r in rows if key(r) == cell]
        ok = ok_rows(rows, cell)
        s = sum(success(r) for r in ok)
        fails = [r for r in ok if not success(r)]
        lo, hi = wilson(s, len(ok)) if ok else (float("nan"), float("nan"))
        cells.append({
            "pattern": cell[0], "density": cell[1], "restarts": cell[2], "trials": len(allr),
            "errors": len(allr) - len(ok), "success": s,
            "success_max_abs": sum(all(e < THRESH for e in r["max_abs"]) for r in ok),
            "count_ok": sum(all(z >= NEAR_ZERO_MIN for z in r["true_zero_min"]) for r in ok),
            "failed": len(fails), "failed_with_larger_volume_than_truth": sum(larger_volume(r) for r in fails),
            "zero_count_bound_bernoulli": zero_bound(cell[1]),
            "seconds": round(sum(r.get("seconds", 0.0) for r in allr), 3),
            "proportion": round(s / len(ok), 4) if ok else None,
            "wilson95": [round(lo, 4), round(hi, 4)], "wilson95_half_width": round((hi - lo) / 2, 4),
            "rules_disagree": sum(success(r) != all(e < THRESH for e in r["max_abs"]) for r in ok),
            "vertex_property_holds": sum(all(z >= NEAR_ZERO_MIN for z in r["est_near_zero_min"]) for r in ok),
        })
    by = {(c["pattern"], c["density"], c["restarts"]): c for c in cells}
    cert_fail = [r for d in (0.8, 0.85, 0.9, 0.95) for r in ok_rows(rows, ("per_column", d, 1)) if not success(r)]
    cert = {"failed_trials": len(cert_fail), "with_larger_volume_than_truth": sum(larger_volume(r) for r in cert_fail)}
    cert["share"] = round(cert["with_larger_volume_than_truth"] / cert["failed_trials"], 4) if cert_fail else None
    restart = []
    for d in (0.8, 0.85):
        single = {r["trial"]: success(r) for r in ok_rows(rows, ("per_column", d, 1))}
        multi = {r["trial"]: success(r) for r in ok_rows(rows, ("per_column", d, 10))}
        pairs = sorted(set(single) & set(multi))
        b = sum(multi[t] and not single[t] for t in pairs)
        c = sum(single[t] and not multi[t] for t in pairs)
        diff = round((b - c) / len(pairs), 4) if pairs else None
        restart.append({"density": d, "pairs": len(pairs), "single_start_success": sum(single[t] for t in pairs),
                        "restart_success": sum(multi[t] for t in pairs), "discordant_restart_only": b,
                        "discordant_single_only": c, "paired_difference": diff,
                        "mcnemar_exact_two_sided_p": round(mcnemar_p(b, c), 4),
                        "within_equivalence_margin_0.10": diff is not None and abs(diff) <= 0.10})
    bern = []
    for d in (0.7, 0.8):
        c = by[("bernoulli", d, 1)]
        bern.append({"density": d, "proportion": c["proportion"], "wilson95_half_width": c["wilson95_half_width"],
                     "count_rule_bound": round(c["zero_count_bound_bernoulli"], 8),
                     "above_bound_by_more_than_half_width":
                         c["proportion"] - c["zero_count_bound_bernoulli"] > c["wilson95_half_width"]})
    p70, p80 = by[("per_column", 0.7, 1)], by[PRIMARY]
    part1 = (p70["success"] / TRIALS >= 0.90 and p80["success"] / TRIALS <= 0.10
             and p70["count_ok"] == p70["trials"] and p80["count_ok"] == p80["trials"])
    part2 = cert["share"] is not None and cert["share"] >= 0.90
    part3 = all(x["within_equivalence_margin_0.10"] for x in restart)
    optimizer = (cert["share"] is not None and cert["share"] < 0.50) or any(
        x["paired_difference"] > 0.10 and x["discordant_restart_only"] >= 6 and x["discordant_single_only"] == 0
        for x in restart)
    paper = p80["success"] >= 35 and by[("per_column", 0.85, 1)]["success"] >= 35
    inconclusive = 5 <= p80["success"] <= 34 or p80["errors"] > 0.05 * p80["trials"]
    outcome = ("inconclusive" if inconclusive else "supported" if part1 and part2 and part3
               else "optimizer, not criterion" if optimizer else "paper curve holds" if paper else "inconclusive")
    return {
        "primary_endpoint": p80["success"], "primary_out_of": p80["trials"] - p80["errors"],
        "primary_wilson95": p80["wilson95"], "primary_target_at_most_4_met": p80["success"] <= 4,
        "companion_0.70_at_least_35_met": p70["success"] >= 35,
        "hypothesis_parts": [part1, part2, part3], "outcome": outcome, "inconclusive_rule": inconclusive,
        "certificate": cert, "restart_control": restart, "bernoulli_check": bern, "cells": cells,
        "rows": len(rows), "error_rows": sum("error" in r for r in rows),
        "rows_with_warnings": sum(bool(r.get("warnings")) for r in rows),
    }


def close(a, b, rel=1e-9):
    return abs(a - b) <= rel * max(1.0, abs(a), abs(b))


def run_checks(raw):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    freeze = json.loads(raw["results/freeze.json"])
    bad = [p for p, h in freeze["files"].items() if sha256(raw["sealed_files"][p]) != h]
    add("seal_hashes", not bad and "PROTOCOL.md" in freeze["files"],
        f"{len(freeze['files']) - len(bad)} of {len(freeze['files'])} sealed files match results/freeze.json")
    analysis = json.loads(raw["results/extension-analysis-run-1.json"])
    ih = analysis.get("inputs_sha256", {})
    add("analysis_input_hashes", ih.get("trials.jsonl") == sha256(raw["trials.jsonl"])
        and ih.get("summary.json") == sha256(raw["summary.json"]),
        "trials.jsonl and summary.json against the hashes the analysis recorded")
    stage = json.loads(raw["results/extension-run.json"])
    add("runner_record_hash", stage.get("runner_record", {}).get("sha256") == sha256(raw["results/extension-run.runner.json"]),
        "results/extension-run.runner.json against the hash in results/extension-run.json")
    rec = json.loads(raw["receipt"])
    add("receipt", rec.get("returncode") == 0 and not rec.get("timed_out")
        and any("run_extension.py" in str(c) for c in rec.get("cmd", [])),
        f"returncode {rec.get('returncode')}, timed_out {rec.get('timed_out')}, {rec.get('seconds')} s")

    try:
        rows = [json.loads(line) for line in raw["trials.jsonl"].decode().splitlines() if line.strip()]
        add("rows_parse", len(rows) == TRIALS * len(CELLS), f"{len(rows)} rows, {TRIALS * len(CELLS)} expected")
    except ValueError as exc:
        add("rows_parse", False, repr(exc))
        return checks, None
    ident = [i for i, r in enumerate(rows) if not (r.get("stream") == "eval" and r.get("I") == 100 and r.get("K") == 10
                                                    and all(len(r.get(f, [])) == 3 for f in ("rel_fro", "max_abs", "logdet_true", "logdet_est", "true_zero_min", "est_near_zero_min")))]
    add("identity_fields", not ident, f"{len(rows) - len(ident)} of {len(rows)} rows have stream eval, I 100, K 10 and 3 modes")
    keys = [key(r) + (r.get("trial"),) for r in rows]
    add("unique_keys", len(set(keys)) == len(keys), f"{len(set(keys))} distinct (pattern, density, restarts, trial) of {len(keys)}")
    want = {c + (t,) for c in CELLS for t in range(TRIALS)}
    add("cohort_membership", set(keys) == want,
        f"missing {len(want - set(keys))}, outside the cohort {len(set(keys) - want)}; cohort is trials 0 to 38 in 10 cells")
    streams = sorted({str(r.get("stream")) for r in rows})
    add("split_eval_only", streams == ["eval"] and all(0 <= (r.get("trial") or 0) < TRIALS for r in rows),
        f"streams {streams}; dev and test streams must not appear")
    order = [c + (t,) for c in CELLS for t in range(TRIALS)]
    prog = [json.loads(line) for line in raw["progress.jsonl"].decode().splitlines() if line.strip()]
    prog_ok = [tuple(p["cell"]) for p in prog] == CELLS and all(p["done"] == TRIALS for p in prog)
    add("row_order", keys == order and prog_ok, "rows in the runner's write order (cells as in progress.jsonl, trials ascending)")
    add("no_errors_or_warnings", all("error" not in r and not r.get("warnings") for r in rows),
        f"{sum('error' in r for r in rows)} error rows, {sum(bool(r.get('warnings')) for r in rows)} rows with warnings")
    okr = [r for r in rows if "error" not in r]
    add("success_flag_matches_rel_fro", all(r.get("success") == success(r) for r in okr),
        f"{sum(r.get('success') != success(r) for r in okr)} rows whose flag differs from every rel_fro < 1e-5")
    add("max_abs_flag_matches", all(r.get("success_max_abs") == all(e < THRESH for e in r["max_abs"]) for r in okr),
        "success_max_abs equals every max_abs < 1e-5")
    add("count_ok_matches", all(r.get("count_ok") == all(z >= NEAR_ZERO_MIN for z in r["true_zero_min"]) for r in okr),
        "count_ok equals at least 9 true zeros in every mode")
    pc = [r for r in okr if r["pattern"] == "per_column"]
    add("per_column_zero_count", all(r["true_zero_min"] == [round((1 - r["density"]) * 100)] * 3 for r in pc),
        f"{len(pc)} per_column rows have exactly round((1 - density) x 100) zeros in the sparsest column of each mode")
    pair_bad = 0
    for d in (0.8, 0.85):
        single = {r["trial"]: r for r in okr if key(r) == ("per_column", d, 1)}
        for r in okr:
            if key(r) == ("per_column", d, 10):
                s = single.get(r["trial"])
                pair_bad += s is None or s["logdet_true"] != r["logdet_true"] or s["true_zero_min"] != r["true_zero_min"]
    add("restart_pairs_same_instance", pair_bad == 0, f"{pair_bad} restart rows whose paired single-start row has a different true factor")

    re = recompute(rows)
    summary = json.loads(raw["summary.json"])
    fields = ("trials", "errors", "success", "success_max_abs", "count_ok", "failed", "failed_with_larger_volume_than_truth")
    mism = []
    for mine, theirs in zip(re["cells"], summary):
        if (theirs["pattern"], theirs["density"], theirs["restarts"]) != (mine["pattern"], mine["density"], mine["restarts"]):
            mism.append("cell order")
            continue
        mism += [f"{theirs['pattern']} {theirs['density']} r{theirs['restarts']} {f}" for f in fields if mine[f] != theirs[f]]
        if not close(mine["zero_count_bound_bernoulli"], theirs["zero_count_bound_bernoulli"]):
            mism.append(f"{theirs['density']} bound")
        if abs(mine["seconds"] - theirs["seconds"]) > 0.002:
            mism.append(f"{theirs['density']} seconds")
    add("summary_counts", len(summary) == len(CELLS) and not mism,
        f"{len(CELLS) * len(fields)} counts recomputed; mismatches: {mism[:6]}")
    am = []
    for mine, theirs in zip(re["cells"], analysis.get("cells", [])):
        for f in ("success", "proportion", "wilson95", "wilson95_half_width", "rules_disagree", "vertex_property_holds",
                  "count_ok", "failed_with_larger_volume_than_truth"):
            if mine[f] != theirs.get(f):
                am.append(f"{mine['pattern']} {mine['density']} r{mine['restarts']} {f}")
    ap = analysis.get("primary", {})
    if (ap.get("success"), ap.get("out_of"), ap.get("wilson95")) != (re["primary_endpoint"], re["primary_out_of"], re["primary_wilson95"]):
        am.append("primary")
    for k in ("failed_trials", "with_larger_volume_than_truth", "share"):
        if analysis.get("certificate", {}).get(k) != re["certificate"][k]:
            am.append(f"certificate {k}")
    for mine, theirs in zip(re["restart_control"], analysis.get("restart_control", [])):
        am += [f"restart {mine['density']} {k}" for k in mine if theirs.get(k) != mine[k]]
    for mine, theirs in zip(re["bernoulli_check"], analysis.get("bernoulli_check", [])):
        am += [f"bernoulli {mine['density']} {k}" for k in mine if theirs.get(k) != mine[k]]
    if analysis.get("outcome") != re["outcome"] or stage.get("outcome") != re["outcome"]:
        am.append("outcome")
    add("analysis_values", not am, f"recomputed estimates against results/extension-analysis-run-1.json; mismatches: {am[:6]}")
    add("primary_endpoint", re["primary_endpoint"] == ap.get("success") and f"{re['primary_endpoint']} of {re['primary_out_of']}" in stage.get("primary", ""),
        f"{re['primary_endpoint']} of {re['primary_out_of']} at per_column 0.80, 1 start; Wilson {re['primary_wilson95']}")
    add("vertex_property", sum(c["vertex_property_holds"] for c in re["cells"]) == len(okr),
        f"{sum(c['vertex_property_holds'] for c in re['cells'])} of {len(okr)} rows have at least 9 near-zero entries in every returned column")
    return checks, re


def corruptions(raw):
    rows = [json.loads(line) for line in raw["trials.jsonl"].decode().splitlines()]
    idx = {key(r) + (r["trial"],): i for i, r in enumerate(rows)}
    prim = [idx[PRIMARY + (t,)] for t in range(TRIALS)]
    win = next(i for i in prim if rows[i]["success"])
    lose = next(i for i in prim if not rows[i]["success"])

    def swap(a, b):
        def f(rs):
            rs[a], rs[b] = rs[b], rs[a]
        return f

    def setf(i, field, value):
        def f(rs):
            rs[i][field] = value
        return f

    def forge_success(rs):
        rs[lose]["success"] = True
        rs[lose]["success_max_abs"] = True
        rs[lose]["rel_fro"] = [1e-12] * 3
        rs[lose]["max_abs"] = [1e-13] * 3

    tests = [
        ("reorder: swap trials 0 and 1 of the primary cell", swap(prim[0], prim[1])),
        ("reorder: swap the first and last rows of the file", swap(0, len(rows) - 1)),
        ("score change: successful primary trial rel_fro raised to 2e-5, flag kept", setf(win, "rel_fro", [2e-5] + rows[win]["rel_fro"][1:])),
        ("score change: failed primary trial log-volume set below the truth", setf(lose, "logdet_est", [t - 1.0 for t in rows[lose]["logdet_true"]])),
        ("membership change: drop one primary-cell row", lambda rs: rs.pop(prim[5])),
        ("membership change: duplicate one primary-cell row", lambda rs: rs.insert(prim[5], copy.deepcopy(rs[prim[5]]))),
        ("membership change: trial index 39, outside the cohort", setf(prim[6], "trial", 39)),
        ("membership change: primary row moved to density 0.85", setf(prim[7], "density", 0.85)),
        ("membership change: one row relabelled to the dev stream", setf(prim[8], "stream", "dev")),
        ("label flip: failed primary trial marked success", setf(lose, "success", True)),
        ("label flip with forged errors: failed primary trial made to look successful", forge_success),
    ]
    out = []
    for name, mutate in tests:
        rs = copy.deepcopy(rows)
        mutate(rs)
        bad = dict(raw, **{"trials.jsonl": ("\n".join(json.dumps(r) for r in rs) + "\n").encode()})
        checks, _ = run_checks(bad)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed),
                    "rejected_without_hash_checks": bool([n for n in failed if n not in HASH_CHECKS]),
                    "failed_checks": failed})
    return out


def main(argv):
    out = argv[1] if len(argv) > 1 else "results/extension-validation.json"
    raw = load()
    checks, re = run_checks(raw)
    tests = corruptions(raw)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] and t["rejected_without_hash_checks"] for t in tests)
    record = {
        "validator": "validate/validate_extension.py",
        "independence": "standard library only; reads raw outputs and PROTOCOL.md; imports nothing from src/ or scripts/",
        "inputs": {f"{RUN}/{k}": sha256(raw[k]) for k in ("trials.jsonl", "progress.jsonl", "summary.json")}
        | {k: sha256(raw[k]) for k in ("results/extension-analysis-run-1.json", "results/extension-run.json",
                                         "results/extension-run.runner.json", "results/freeze.json", "PROTOCOL.md")}
        | {"results/receipts/extension-run-1.json.gz": sha256(read("results/receipts/extension-run-1.json.gz"))},
        "definitions": {"success": "every mode's rel_fro < 1e-5", "success_max_abs": "every mode's max_abs < 1e-5",
                        "count_rule": "true_zero_min >= 9 in every mode", "certificate": "logdet_est > logdet_true + 1e-9 in at least one mode",
                        "vertex_property": "est_near_zero_min >= 9 in every mode", "wilson": f"95%, z = {Z:.6f}",
                        "bernoulli_bound": "P(Binomial(100, 1 - density) >= 9) ** 30"},
        "passed": passed, "checks": checks, "corruption_tests": tests, "recomputed": re,
    }
    with open(os.path.join(PKG, out), "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed {passed}: {sum(c['ok'] for c in checks)} of {len(checks)} checks; "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected; primary {re['primary_endpoint']} of {re['primary_out_of']}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
