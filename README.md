# Volume-regularized nonnegative Tucker decomposition: where single-start recovery stops

[Study website](https://harsh23kashyap.github.io/volume-ntd-recovery-check/)

This repository reimplements the noiseless recovery test (Fig. 3) of Y. Sun and K. Huang, "Volume-Regularized Nonnegative Tucker Decomposition with Identifiability Guarantees", IEEE ICASSP 2023 (author manuscript PMC11110042), and measures where the per-factor max-volume initialization stops recovering the true factors. No code or outputs are released with the paper, so every number here comes from our own numpy and scipy implementation in `src/ntd_volume.py`.

## The question

The paper's Fig. 3 reports near-perfect recovery up to latent density 0.90 for 100 x 100 x 100 tensors of multilinear rank 10. On a reimplementation built from the paper's text, at which density does single-start recovery fail, and is the failure caused by the search or by the volume criterion itself?

## The finding

- Actual local execution under a sealed protocol (`results/freeze.json`), 390 of 390 trials, 0 error rows.
- Primary endpoint, density 0.80, one start: 1 of 39 trials recovered all 3 factors (95% Wilson interval 0.0045 to 0.1318). At 0.70: 37 of 39. At 0.75: 21 of 39. At 0.85, 0.90 and 0.95: 0 of 39 each.
- Control, same instances with 10 random restarts per factor: 1 of 39 at 0.80 and 0 of 39 at 0.85, with 0 discordant pairs against the single start. Ten times the search left the transition where it was.
- In 155 of 155 failed single-start trials at densities 0.80 to 0.95, the returned factor had a larger log-volume than the true factor in at least one mode, so the criterion itself preferred a wrong feasible factor.
- Main limit: Fig. 3 reads 1.0 at 0.80. We read the difference as a difference in setup (zero placement, factor distribution, error rule, or the volume step of the paper's reference [21], which we did not read), not as an error in the paper. One size, noiseless data and initialization only were tested.

Full numbers are in `FINDINGS.md` and `CLAIMS.md`.

## What was reproduced, extended and measured

- Reproduced: the Fig. 3 setting on a development slice of 40 trials (`BASELINE_FIDELITY.md`). The ordering matched but the transition was shifted, outside the tolerance written before the run.
- Extended and measured: a sealed evaluation of 390 trials over 10 cells (`PROTOCOL.md`), with a 10-restart control and a second zero pattern.
- The site in `website/` lets a reader pick a density and a trial, compare the true and returned log-volumes mode by mode, compare against 10 restarts, and export a trial record that `website/tools/check_export.py` checks.

## Install and run

Needs uv (0.11.31 was used), Node.js with npm, and the `prt` toolkit at `../../toolkit` for seal checks and receipts.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 validate/validate_extension.py "$(mktemp -d)/validation.json"
python3 validate/compare_rerun.py --dry
cd website && npm ci && npm run build && npm run check && npm run preview
```

The sealed evaluation (about 4 minutes) and the clean rerun (about 8 minutes) are in `environment/README.md` and `scripts/rerun_clean.py`. The runners refuse to overwrite existing outputs.

## Evidence labels

- actual local execution: the baseline slice and the sealed evaluation.
- separately implemented local validation: `validate/validate_extension.py`, standard library only, 20 of 20 checks and 11 of 11 planted corruptions rejected.
- clean rerun: `results/rerun/run-2`, 390 of 390 success flags equal to the sealed run.
- locally QA checked: the site, 40 of 40 automated checks.
- unrun: reading reference [21], Fig. 4 (noisy data), Algorithm 1's iterations, a literature search, a screen-reader session and a usability session.

## Limits

One tensor size (I = 100, K = 10), noiseless data, initialization only, 39 trials per cell (Wilson half-width at most 0.15). The result places this reimplementation's transition; it says nothing about where the authors' code places it.

## Licenses and credits

Our code is MIT (`LICENSE`). Data and paper terms are in `DATA_AND_LICENSES.md`; credits for the paper, build tools and the Unslop checklist are in `THIRD_PARTY_NOTICES.md`.

Written by Harsh Kashyap with help from AI coding assistants. This project is not affiliated with or endorsed by the paper's authors or the University of Florida.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
