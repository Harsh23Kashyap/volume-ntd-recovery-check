# Exposure ledger

Every look at outcome data before the seal. Seed streams are set in src/ntd_volume.py (trial_rng): "test" = 3, "dev" = 1, "eval" = 2. No evaluation-stream trial had run when the protocol was sealed; one early unit test drew 3 uniform numbers from that stream and no outcome (see the unit-test row).

| Date | Stream | What ran | Trials | Seen | Used for |
|---|---|---|---|---|---|
| 2026-12-02 | test | smoke test, three-factor trials at density 0.85 and 0.95, per_column | 2 | both failed | finding the volume-step behaviour before the fidelity sections were written |
| 2026-12-02 | test | single-factor runs at density 0.50, 0.60, 0.70, 0.80, 4 each | 16 | 4, 4, 4, 0 of 4 succeeded | checking the volume step recovers sparse factors at all |
| 2026-12-02 | test | volume comparison on one instance at 0.85, 15 restarts | 1 instance | every restart reached the same factor, log-volume -21.2858 against -21.3812 for the truth | showing the failure is in the criterion |
| 2026-12-02 | test | unit tests (pytest): one three-factor trial at density 0.50, plus factor draws from fixed numpy seeds outside the streams | 1 trial | pass or fail of tests only | code checks; an early test version drew 3 uniform numbers from the eval stream to check stream separation (no trial, no outcome); it now uses the test stream |
| 2026-12-02 | dev | development-slice baseline, 8 cells | 40 | see BASELINE_FIDELITY.md | fidelity verdict, hypothesis, discriminating-power check |
| 2026-12-02 | eval | none | 0 | nothing | reserved for the sealed run |

## After the seal

| Date | Stream | What ran | Trials | Seen | Used for |
|---|---|---|---|---|---|
| 2026-12-02 | eval | sealed evaluation, results/extension/run-1 | 390 | see results/extension-analysis-run-1.json | primary endpoint |
| 2026-12-02 | eval | clean rerun results/rerun/run-1, interrupted when the session ended; no receipt, no summary.json, no environment.json | 291 of 390 (7 of 10 cells complete, cell per_column 0.85 with 10 restarts stopped after trial 17) | success flag equal to the sealed run in 291 of 291 rows, log-volume difference 0.0 | nothing; kept as written, not used in results/rerun.json |
| 2026-12-05 | eval | clean rerun results/rerun/run-2, a new directory, same locked environment, bytecode off | 390 | see results/rerun.json | rerun comparison |
