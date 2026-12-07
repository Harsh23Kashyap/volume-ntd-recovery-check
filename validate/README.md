# validate

Written separately from the producer code and standard library only; neither script imports src/ or scripts/.

- `validate_extension.py [out]`: recomputes every cell from the raw trial rows and checks them against the analysis, the runner record, the seal and the receipt; also plants 11 corruptions and must reject all of them. Pass a path under `$(mktemp -d)` to avoid overwriting results/extension-validation.json.
- `compare_rerun.py [--dry]`: compares results/rerun/run-2 with the sealed run by success flag, cell counts and log-volume (tolerance 1e-8); `--dry` prints without writing results/rerun.json.
