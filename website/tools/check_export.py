"""Check an exported trial record against the site's data file. Usage: python3 website/tools/check_export.py <export.json> [data.json]"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "..", "dist", "data.json")
TRIAL_KEYS = ("density", "trial", "restarts", "logdet_true", "logdet_est", "rel_fro", "true_zero_min", "est_near_zero_min", "success")


def main(argv):
    exp = json.load(open(argv[1]))
    data = json.load(open(argv[2] if len(argv) > 2 else DEFAULT_DATA))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("data file does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the data file")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if exp.get("kind") != "trial-record":
        problems.append("kind is not trial-record")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or any(i not in ids for i in exp["claim_ids"]):
        problems.append("claim_ids missing or unknown")
    rows = {(t["density"], t["trial"], t["restarts"]): t for t in data["trials"]}
    one = exp.get("trial") or {}
    if one.get("restarts") != 1 or rows.get((one.get("density"), one.get("trial"), 1)) != {k: one.get(k) for k in TRIAL_KEYS}:
        problems.append("trial does not match a single-start row in the data file")
    ten = exp.get("restart_trial")
    if ten is not None:
        if (ten.get("density"), ten.get("trial")) != (one.get("density"), one.get("trial")) or rows.get((ten["density"], ten["trial"], 10)) != {k: ten.get(k) for k in TRIAL_KEYS}:
            problems.append("restart_trial does not match the 10-restart row of the same trial")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
