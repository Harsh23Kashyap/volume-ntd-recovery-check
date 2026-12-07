# Findings

Paper: Y. Sun and K. Huang, "Volume-Regularized Nonnegative Tucker Decomposition with Identifiability Guarantees", IEEE ICASSP 2023 (author manuscript PMC11110042). Setting: Fig. 3, noiseless tensors of size 100 x 100 x 100, multilinear rank 10, per-factor max-volume initialization, success when all 3 factor errors are below 1e-5. Everything below comes from our reimplementation (src/ntd_volume.py), because no code or outputs are released.

## Primary result

- Actual local execution, sealed protocol (results/freeze.json), 390 of 390 trials, 0 error rows.
- Primary endpoint, per_column zeros, density 0.80, 1 start: 1 of 39 trials recovered all 3 factors (95% Wilson interval 0.0045 to 0.1318). The pre-registered target was at most 4 of 39: met.
- Companion cell, density 0.70: 37 of 39 (Wilson 0.8311 to 0.9858); at least 35 of 39 were needed: met.
- Transition cell, density 0.75: 21 of 39 (Wilson 0.3857 to 0.6843).
- Densities 0.85, 0.90 and 0.95: 0 of 39 each.
- In 39 of 39 trials at every density from 0.70 to 0.90, every column of the true factors had at least 9 zeros, which is the paper's rule of thumb for identifiability. Recovery still failed in 38 of 39 trials at 0.80.
- Outcome by the protocol's rules: supported. The primary count is outside the inconclusive band of 5 to 34 of 39.

## Control beside it

- Same instances, 10 random restarts per factor, paired by trial: 1 of 39 at density 0.80 (single start: 1 of 39) and 0 of 39 at 0.85 (single start: 0 of 39). 0 discordant pairs in both cells, paired difference 0.00, inside the 0.10 margin. Ten times the search did not move the transition.
- Volume certificate: in 155 of 155 failed single-start trials at densities 0.80 to 0.95, the returned factor had a larger log-volume than the true factor in at least one mode. In these trials the criterion preferred a wrong feasible factor; the optimizer did not stop short of the truth.

## Difference from the paper

Fig. 3 of the paper reads success 1.0 at densities 0.80 and 0.85 and about 0.98 at 0.90. On this pipeline the transition sits between 0.70 and 0.80. We read this as a difference in setup that we cannot resolve without the authors' generator and code, not as an error in the paper. Candidate causes: how zeros are placed (the paper says "a portion of randomly selected elements"), an unstated detail of the factor distribution, the error rule behind the 1e-5 threshold, or a volume step that differs from the one in reference [21], which we did not read.

## What failed or was weak

- Baseline fidelity, development slice of 40 trials: ordering reproduced but shifted, outside the tolerance stated before the run (BASELINE_FIDELITY.md).
- Second zero pattern (each entry zero with probability 1 - density): 26 of 39 at 0.70 and 0 of 39 at 0.80. Neither is above the binomial bound for all 30 columns having at least 9 zeros (0.99999745 and 0.9747), so no code error is flagged. Under this pattern the count rule held in only 37 of 39 trials at 0.80.
- The relative Frobenius rule and the maximum-entry rule disagreed in 1 of 390 trials (bernoulli, 0.70: 26 against 27 of 39).
- The first clean rerun was interrupted at 291 of 390 rows and is kept but not used (results/exposure-ledger.md).

## Checks

- Separately implemented local validation (validate/validate_extension.py, standard library only, reads raw outputs): 20 of 20 checks pass; 11 of 11 planted corruptions rejected; primary recomputed as 1 of 39.
- Clean rerun (results/rerun/run-2, same locked environment): 390 of 390 success flags equal, every cell count equal, log-volume difference 0.0 against a 1e-8 tolerance.
- Every returned column in 390 of 390 trials had at least 9 entries below 1e-9, as a linear-program vertex must.

## Limits

- One size (I = 100, K = 10), noiseless data, initialization only. Algorithm 1's iterations, noisy data (Fig. 4) and other sizes are not tested.
- 39 trials per cell; Wilson half-width at most 0.15 per cell.
- The result places this reimplementation's transition. It says nothing about where the authors' own code places it.

## Unrun

- Reading reference [21] (Huang, Fu and Sidiropoulos, NeurIPS 2016) to compare its volume step and stopping rule with ours.
- Fig. 4, any noisy-data test, and Algorithm 1's iterations.
- A literature search for prior reports of this transition.
- An exploratory comparison of returned log-volumes between the restart and single-start arms.
