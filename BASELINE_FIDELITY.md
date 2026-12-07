# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-02 before the development-slice baseline ran. Disclosure: before writing them, a smoke test on a separate seed stream ("test", never reused) ran 2 three-factor trials (density 0.85 and 0.95, both failed) and 16 single-factor trials (4 each at density 0.50, 0.60, 0.70 and 0.80; 4 of 4 succeeded at each of the first three, 0 of 4 at 0.80). The tolerance below was not loosened after seeing that.

## Reported

- Source: Sun and Huang, ICASSP 2023, Section 3, Fig. 3 (author manuscript PMC11110042, figure file nihms-1986151-f0004.jpg).
- Setting: noiseless 3-way tensors, I = 100 and K = 10 in every mode, 100 random instances per latent density, initialization strategy of Algorithm 1 only, permutation fixed with the Hungarian algorithm, success when the estimation errors of all 3 factors are below 1e-5.
- Numbers read from the plot: success 1.0 from density 0.50 to 0.85, about 0.98 at 0.90, 0 at 0.95. Text: success "remains close to 1 even when the latent density is at the marginal 90%, but quickly goes to zero once it becomes higher."
- No code, logs or outputs are released, so the baseline is a reimplementation run on a development slice, not a replay.

## Ours

- Code: src/ntd_volume.py (numpy 2.2.6, scipy 1.15.3 HiGHS linear programs, Python 3.12.13).
- Same: tensor size, ranks, noiseless data, exponential positive entries, columns rescaled to sum to 1, Hungarian matching, the 1e-5 threshold.
- Assumptions where the paper is silent:
  - Zero pattern: the paper says "a portion of randomly selected elements" is set to zero. Primary reading here: exactly round((1 - density) x 100) zeros at random rows of every column ("per_column"). Second reading: each entry zero with probability 1 - density ("bernoulli").
  - Exponential rate 1. The rate cancels when columns are rescaled to sum to 1.
  - Core entries uniform on [0, 1]. In the noiseless test only each mode's column space reaches the volume step, and any core with full-rank unfoldings gives the same column spaces.
  - Orthonormal start: the top 10 eigenvectors of each unfolding's Gram matrix. With exact multilinear rank 10 this is the subspace HOOI or HOQRI would return.
  - Volume step: maximize |det M| subject to Q M >= 0 and unit column sums, one column at a time (det M is linear in one column, so each update is the better of two linear programs), from a random Gaussian M, until a sweep raises log|det M| by less than 1e-12 relative, at most 200 sweeps. Reference [21] of the paper was not read (quick depth), so this follows the paper's description of the step and our reading notes, not [21] itself.
  - Error: relative Frobenius error per factor after matching; the maximum absolute entry error is recorded too.
- Development slice: seed stream "dev", 5 trials per cell; per_column at densities 0.50, 0.70, 0.80, 0.85, 0.90 and 0.95; bernoulli at 0.85 and 0.90. 40 trials in total. These seeds are never used for evaluation.

## Tolerance

Stated before the development run. With 5 trials per cell, the slice can only check the shape of the curve:

- Within tolerance: per_column success at least 4 of 5 at every density from 0.50 to 0.90, and at most 1 of 5 at 0.95.
- Ordering reproduced but shifted: success falls from at least 4 of 5 to at most 1 of 5 as density rises, but the drop happens at or below 0.85.
- Not reproduced: no drop, or success below 4 of 5 at density 0.50.

## Verdict

Filled 2026-12-02 after the development run (actual local execution; results/baseline/dev-trials.jsonl, dev-summary.json, receipt private/receipts/baseline-dev.json.gz, kept private because its command line holds local folder paths, return code 0, 9.1 s).

| Cell | Success | Paper (read from Fig. 3) |
|---|---|---|
| per_column 0.50 | 5 of 5 | 1.0 |
| per_column 0.70 | 5 of 5 | 1.0 |
| per_column 0.80 | 0 of 5 | 1.0 |
| per_column 0.85 | 0 of 5 | 1.0 |
| per_column 0.90 | 0 of 5 | about 0.98 |
| per_column 0.95 | 0 of 5 | 0 |
| bernoulli 0.85 | 0 of 5 | not reported |
| bernoulli 0.90 | 0 of 5 | not reported |

- Verdict: ordering reproduced but shifted, outside tolerance. Success falls from 5 of 5 to 0 of 5 as density rises, but the drop is between 0.70 and 0.80, not between 0.90 and 0.95.
- What the failures look like: in all 30 failed trials the returned factor had a larger log-volume than the true factor in at least one mode, so the criterion preferred a wrong feasible factor; more optimization cannot fix that. Successful trials had errors at or below 4.6e-12 and failed trials at least 1.1e-2 in their worst mode, so the Frobenius and maximum-entry rules agree on all 40 trials. Every returned column had at least 9 entries below 1e-9, as a linear-program vertex must.
- Discrepancy decision: the gap is not closed here. Possible causes we cannot separate without the authors' code: an unstated detail of the generator (zero placement, per-entry exponential parameters), a different error rule, or a different volume step in [21]. The evaluation keeps the paper's setting and our stated assumptions, pre-registers the shifted transition as the hypothesis, and adds the restart control and the volume certificate so a sealed run can say whether the shift is a criterion effect. The comparison with the paper's 0.85 and 0.90 values stays a reported discrepancy, not a finding about the paper.
- Code version: the run used src/ntd_volume.py before two lines were wrapped to ignore BLAS warning flags (no numeric change); the sealed version is the one hashed in results/freeze.json.
