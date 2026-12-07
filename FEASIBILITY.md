# Feasibility

Checked 2026-12-02 on the Apple laptop (CPU only).

## Tools

- uv 0.11.31 (Homebrew build), CPython 3.12.13 managed by uv.
- numpy 2.2.6, scipy 1.15.3 (HiGHS linear programs, Hungarian assignment, binomial tail), pytest 8.3.5. Full pins in environment/uv.lock.

## Install commands actually used

```
cd environment
uv lock
uv sync
```

`uv lock` resolved 8 packages; `uv sync` installed 6 (iniconfig 2.3.1, numpy 2.2.6, packaging 26.4, pluggy 1.7.0, pytest 8.3.5, scipy 1.15.3) into environment/.venv.

## Pinned inputs

- Paper text: cache/papers/kejun-huang/PMC11110042.jats.xml, sha256 11839e66482374eb08657a4df8f0d7e3f57d414c38bc4706008f10de8f485fd1 (source and figure hashes in SOURCES.md).
- Lockfile: environment/uv.lock, sha256 7cbca38e16a992ce39d61c5fd75d7ae65be4cd7d7a22cae2d80f9e128c0108f4.
- Data: synthetic, generated from fixed seed streams in src/ntd_volume.py (trial_rng). No downloads.

## Preflight results

- Unit tests: 10 of 10 passed (`environment/.venv/bin/python -m pytest -q tests`), 0.8 to 1.1 s.
- Development-slice baseline: 40 trials in 9.1 s inside the receipt (private/receipts/baseline-dev.json.gz, kept private because its command line holds local folder paths; return code 0), 0.10 to 0.26 s per trial.
- The macOS BLAS sets floating-point warning flags on some finite matrix products; the code ignores the flags there and checks that the outputs are finite instead.
- Evaluation cost, unrun estimate: 312 single-start trials at about 0.2 s and 78 ten-restart trials at about 2 s, about 4 minutes in total.
