# Environment

Needs uv (0.11.31 was used) and network access for the first install only. uv downloads CPython 3.12 if it is missing.

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`uv sync --frozen` installs exactly the versions in uv.lock (numpy 2.2.6, scipy 1.15.3, pytest 8.3.5) into environment/.venv. The scripts also import the toolkit's `prt` package from `../../toolkit` relative to the package folder, for seal checks and receipts; outside this laptop's folder layout, put the toolkit on `PYTHONPATH`.

Runs:

- Development baseline (already run; its receipt was written to results/receipts/ and then moved to private/receipts/; a rerun refuses to overwrite results/baseline/): `environment/.venv/bin/python scripts/receipt.py results/receipts/baseline-dev.json.gz -- environment/.venv/bin/python scripts/run_baseline.py`
- Sealed evaluation (refuses to start if the seal in results/freeze.json does not match): `environment/.venv/bin/python scripts/receipt.py results/receipts/extension-run-1.json.gz -- environment/.venv/bin/python scripts/run_extension.py`

No credentials, GPU or Docker are needed.
