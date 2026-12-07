# scripts

- `run_baseline.py`: the 40-trial development baseline (already run; refuses to overwrite results/baseline/).
- `run_extension.py`: the sealed evaluation, 10 cells of 39 trials; checks the seal before the first trial.
- `analyze_extension.py`: the analysis PROTOCOL.md defines, for one run; never overwrites its output.
- `rerun_clean.py <run name>`: a clean rerun into results/rerun/<run name>; run-1 was interrupted, run-2 is the complete one.
- `receipt.py <receipt> -- <command>`: wraps a command and writes a gzip receipt of it.

Run each from the package folder with `environment/.venv/bin/python` and the toolkit on PYTHONPATH (`../../toolkit`).
