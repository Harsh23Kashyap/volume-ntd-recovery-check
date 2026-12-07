# Claims

Every sentence and number planned for the site and the email. Machine-readable copy: claims.json.

## C1 (actual local execution)

At density 0.80 with exactly 20 zeros in every column, the max-volume initialization recovered all 3 factors in 1 of 39 noiseless trials (95% interval 0.0045 to 0.1318).

- Evidence: results/extension-analysis-run-1.json#/primary/success, results/extension-analysis-run-1.json#/primary/out_of, results/extension-analysis-run-1.json#/primary/wilson95
- Display values: 0.80, 20, 3, 1, 39, 95%, 0.0045, 0.1318

## C2 (actual local execution)

At density 0.70 it recovered all 3 factors in 37 of 39 trials, and at 0.75 in 21 of 39.

- Evidence: results/extension-analysis-run-1.json#/cells/0/success, results/extension-analysis-run-1.json#/cells/1/success
- Display values: 0.70, 3, 37, 39, 0.75, 21

## C3 (actual local execution)

At densities 0.85, 0.90 and 0.95 it recovered the factors in 0 of 39 trials each.

- Evidence: results/extension-analysis-run-1.json#/cells/3/success, results/extension-analysis-run-1.json#/cells/4/success, results/extension-analysis-run-1.json#/cells/5/success
- Display values: 0.85, 0.90, 0.95, 0, 39

## C4 (actual local execution)

Every column of the true factors had at least 9 zeros in 39 of 39 trials at each density from 0.70 to 0.90.

- Evidence: results/extension-analysis-run-1.json#/cells/0/count_ok, results/extension-analysis-run-1.json#/cells/2/count_ok, results/extension-analysis-run-1.json#/cells/4/count_ok
- Display values: 9, 39, 0.70, 0.90

## C5 (actual local execution)

With 10 random restarts on the same instances, success was 1 of 39 at 0.80 and 0 of 39 at 0.85, the same as one start, with 0 discordant pairs.

- Evidence: results/extension-analysis-run-1.json#/restart_control/0, results/extension-analysis-run-1.json#/restart_control/1
- Display values: 10, 1, 39, 0.80, 0, 0.85

## C6 (actual local execution)

In 155 of 155 failed single-start trials from density 0.80 to 0.95, the returned factor had a larger log-volume than the true factor in at least one mode.

- Evidence: results/extension-analysis-run-1.json#/certificate
- Display values: 155, 0.80, 0.95

## C7 (actual local execution)

The paper's Fig. 3 reads success 1.0 at densities 0.80 and 0.85 and about 0.98 at 0.90; we read the gap as a difference in setup that needs the authors' generator and code to resolve.

- Evidence: results/extension-analysis-run-1.json#/paper_fig3_per_column, BASELINE_FIDELITY.md
- Display values: 3, 1.0, 0.80, 0.85, 0.98, 0.90

## C8 (actual local execution)

With each entry zeroed independently, success was 26 of 39 at density 0.70 and 0 of 39 at 0.80.

- Evidence: results/extension-analysis-run-1.json#/cells/8/success, results/extension-analysis-run-1.json#/cells/9/success, results/extension-analysis-run-1.json#/bernoulli_check
- Display values: 26, 39, 0.70, 0, 0.80

## C9 (separately implemented local validation)

A separately written validator that reads only the raw outputs passed 20 of 20 checks and rejected 11 of 11 planted corruptions.

- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 20, 11

## C10 (clean rerun)

A clean rerun in the same locked environment matched the sealed run in 390 of 390 success flags.

- Evidence: results/rerun.json#/matched, results/rerun.json#/compared
- Display values: 390

## C11 (unrun)

Not tested: Algorithm 1's iterations, noisy data (Fig. 4), other tensor sizes, and the volume step of reference [21].

- Evidence: PROTOCOL.md
- Display values: 1, 4, 21

