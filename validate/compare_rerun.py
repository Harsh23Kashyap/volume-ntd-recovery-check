"""Compare the clean rerun (results/rerun/run-2) with the sealed run (results/extension/run-1), stage 11.

Rules from PROTOCOL.md, Rerun tolerance: the same success flag in every trial and the same counts in
every cell; per-factor errors on successful trials below 1e-5; log-volumes within 1e-8. Timings are
excluded. Standard library only; uses the independent validator's recomputation, not producer code.

Usage: python3 validate/compare_rerun.py [--dry]   (writes results/rerun.json unless --dry)
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402

ORIG = "results/extension/run-1"
RERUN = "results/rerun/run-2"  # run-1 was interrupted after 291 of 390 rows
LOGVOL_TOL = 1e-8
COUNT_FIELDS = ("trials", "errors", "success", "success_max_abs", "count_ok", "failed",
                "failed_with_larger_volume_than_truth")
COMMAND = ("cd toolkit && PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<package>/results/rerun/no-pycache-dir "
           "python3 -m prt heavy -- ../projects/volume-ntd-recovery-check/environment/.venv/bin/python -B "
           "../projects/volume-ntd-recovery-check/scripts/receipt.py ../projects/volume-ntd-recovery-check/results/receipts/rerun-2.json.gz -- "
           "../projects/volume-ntd-recovery-check/environment/.venv/bin/python -B ../projects/volume-ntd-recovery-check/scripts/rerun_clean.py run-2")


def rows_of(rel):
    with open(os.path.join(v.PKG, rel, "trials.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def compare(a_rows, b_rows):
    diffs, info = [], {}
    ka = {v.key(r) + (r["trial"],): r for r in a_rows}
    kb = {v.key(r) + (r["trial"],): r for r in b_rows}
    if len(ka) != len(a_rows) or len(kb) != len(b_rows):
        diffs.append("duplicate trial keys")
    if set(ka) != set(kb):
        diffs.append(f"trial sets differ: {len(set(ka) - set(kb))} only in the sealed run, {len(set(kb) - set(ka))} only in the rerun")
    common = sorted(set(ka) & set(kb), key=str)
    errs = [k for k in common if "error" in ka[k] or "error" in kb[k]]
    if errs:
        diffs.append(f"{len(errs)} trials with an error row in one of the runs")
    common = [k for k in common if k not in errs]
    flag = [k for k in common if ka[k]["success"] != kb[k]["success"]]
    if flag:
        diffs.append(f"success flag differs in {len(flag)} trials, first {list(flag[0])}")
    ca, cb = v.recompute(a_rows)["cells"], v.recompute(b_rows)["cells"]
    for x, y in zip(ca, cb):
        bad = [f for f in COUNT_FIELDS if x[f] != y[f]]
        if bad:
            diffs.append(f"cell {x['pattern']} {x['density']} r{x['restarts']}: counts differ in {bad}")
    succ = [k for k in common if kb[k]["success"]]
    worst = max((max(kb[k]["rel_fro"]) for k in succ), default=0.0)
    if worst >= v.THRESH:
        diffs.append(f"a successful rerun trial has a factor error {worst} >= 1e-5")
    dv = max((abs(p - q) for k in common for f in ("logdet_est", "logdet_true")
              for p, q in zip(ka[k][f], kb[k][f])), default=0.0)
    if dv > LOGVOL_TOL:
        diffs.append(f"log-volume differs by {dv} > 1e-8")
    info["trials_compared"] = len(common)
    info["success_flags_equal"] = len(common) - len(flag)
    info["max_logvolume_abs_difference"] = dv
    info["max_rel_fro_among_rerun_successes"] = worst
    info["max_rel_fro_abs_difference"] = max((abs(p - q) for k in common for p, q in zip(ka[k]["rel_fro"], kb[k]["rel_fro"])), default=0.0)
    for f in ("success_max_abs", "count_ok", "sweeps", "true_zero_min", "est_near_zero_min", "warnings"):
        info[f"{f}_equal"] = sum(ka[k].get(f) == kb[k].get(f) for k in common)
    info["byte_identical_without_seconds"] = all(
        {f: x for f, x in ka[k].items() if f != "seconds"} == {f: x for f, x in kb[k].items() if f != "seconds"} for k in common)
    return diffs, info


def self_tests(rows):
    """The comparator must accept the sealed run against itself and reject planted differences."""
    out = []
    same, _ = compare(rows, copy.deepcopy(rows))
    out.append({"name": "sealed run against itself", "expected_match": True, "matched": not same})
    plants = []
    r1 = copy.deepcopy(rows)
    i = next(n for n, r in enumerate(r1) if v.key(r) == v.PRIMARY and not r["success"])
    r1[i]["success"] = True
    plants.append(("one success flag flipped", r1))
    r2 = copy.deepcopy(rows)
    r2[0]["logdet_est"] = [x + 1e-7 for x in r2[0]["logdet_est"]]
    plants.append(("log-volume shifted by 1e-7", r2))
    r3 = copy.deepcopy(rows)
    r3.pop(5)
    plants.append(("one trial missing", r3))
    for name, rs in plants:
        d, _ = compare(rows, rs)
        out.append({"name": name, "expected_match": False, "matched": not d})
    return out


def main(argv):
    a, b = rows_of(ORIG), rows_of(RERUN)
    diffs, info = compare(a, b)
    rerun_checks, _ = v.run_checks(dict(v.load(), **{k: v.read(f"{RERUN}/{k}") for k in ("trials.jsonl", "progress.jsonl")}))
    row_checks = [c for c in rerun_checks if c["name"] in (
        "rows_parse", "identity_fields", "unique_keys", "cohort_membership", "split_eval_only", "row_order",
        "no_errors_or_warnings", "success_flag_matches_rel_fro", "max_abs_flag_matches", "count_ok_matches",
        "per_column_zero_count", "restart_pairs_same_instance", "vertex_property")]
    with open(os.path.join(v.PKG, RERUN, "summary.json")) as f:
        rs = json.load(f)
    with open(os.path.join(v.PKG, ORIG, "summary.json")) as f:
        os_ = json.load(f)
    for x, y in zip(os_, rs):
        bad = [f for f in COUNT_FIELDS if x[f] != y[f]]
        if bad:
            diffs.append(f"runner summaries differ at {x['pattern']} {x['density']} r{x['restarts']}: {bad}")
    with open(os.path.join(v.PKG, RERUN, "environment.json")) as f:
        env = json.load(f)
    tests = self_tests(a)
    re_b = v.recompute(b)
    record = {
        "label": "clean rerun",
        "environment": (f"the locked environment/.venv (no new build): Python {env['python']}, numpy {env['numpy']}, "
                        f"scipy {env['scipy']}; bytecode writing off ({env['dont_write_bytecode']}), "
                        f"PYTHONPYCACHEPREFIX pointed at a folder that does not exist so no __pycache__ file was read "
                        f"(prefix set {env['pycache_prefix_set']}, folder created {env['pycache_prefix_dir_exists_after_run']})"),
        "commands": [COMMAND, "python3 -B validate/compare_rerun.py"],
        "rerun_directory": RERUN,
        "rerun_environment_record": env,
        "inputs": {f"{p}/{k}": v.sha256(v.read(f"{p}/{k}")) for p in (ORIG, RERUN) for k in ("trials.jsonl", "summary.json")},
        "compared": ["trial key set (pattern, density, restarts, trial)", "success per trial",
                     "per-cell counts: " + ", ".join(COUNT_FIELDS), "rel_fro of successful rerun trials (< 1e-5)",
                     "logdet_est and logdet_true per mode (within 1e-8)", "runner summary.json counts"],
        "excluded_fields": ["seconds", "progress elapsed_s", "runner summary seconds"],
        "tolerances": {"success": "exact", "cell counts": "exact", "rel_fro on successes": "< 1e-5",
                       "log-volume": LOGVOL_TOL},
        "informational": info,
        "rerun_row_checks": row_checks,
        "rerun_primary_endpoint": {"success": re_b["primary_endpoint"], "out_of": re_b["primary_out_of"],
                                   "wilson95": re_b["primary_wilson95"], "outcome": re_b["outcome"]},
        "comparator_self_tests": tests,
        "matched": not diffs and all(t["matched"] == t["expected_match"] for t in tests) and all(c["ok"] for c in row_checks),
        "differences": diffs,
    }
    text = json.dumps(record, indent=1)
    if "--dry" in argv:
        print(text)
        return 0
    with open(os.path.join(v.PKG, "results", "rerun.json"), "x") as f:
        f.write(text)
    print(f"matched {record['matched']}; {info['trials_compared']} trials; differences {diffs}")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
