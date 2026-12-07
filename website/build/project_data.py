"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


TRIALS = os.path.join("results", "extension", "run-1", "trials.jsonl")
ANALYSIS = os.path.join("results", "extension-analysis-run-1.json")
TRIAL_FIELDS = ("density", "trial", "restarts", "logdet_true", "logdet_est", "rel_fro", "true_zero_min", "est_near_zero_min", "success")


def project_trials():
    rows = [json.loads(line) for line in open(os.path.join(PKG, TRIALS))]
    return [{k: r[k] for k in TRIAL_FIELDS} for r in rows if r["pattern"] == "per_column"]


def project_cells():
    cells = json.load(open(os.path.join(PKG, ANALYSIS)))["cells"]
    return [{k: c[k] for k in ("density", "restarts", "success", "trials")} for c in cells if c["pattern"] == "per_column"]


def project_paper():
    # Only the densities whose Fig. 3 reading is stated in claim C7.
    fig3 = json.load(open(os.path.join(PKG, ANALYSIS)))["paper_fig3_per_column"]
    return [{"density": d, "reading": fig3[d]["paper"]} for d in ("0.8", "0.85", "0.9")]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims]}
    data["trials"] = project_trials()
    data["cells"] = project_cells()
    data["paper_fig3"] = project_paper()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
