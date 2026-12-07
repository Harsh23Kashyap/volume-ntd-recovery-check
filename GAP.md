# Gap

Paper: Sun and Huang, "Volume-Regularized Nonnegative Tucker Decomposition with Identifiability Guarantees", IEEE ICASSP 2023 (author manuscript PMC11110042).

## Demonstrated

- Theorem 1: a nonnegative Tucker model is identifiable up to permutation and scaling when every factor is sufficiently scattered and the factors maximize the summed log-volume criterion, problem (4). The core needs no sign constraint. The proof is deferred to a journal version.
- Fig. 3: on noiseless 100 x 100 x 100 tensors with multilinear rank 10, 100 random instances per latent density, the initialization of Algorithm 1 recovers all 3 factors to error below 1e-5 with probability 1.0 from density 0.50 to 0.85, about 0.98 at 0.90 and 0 at 0.95 (values read from the plot).
- Fig. 4: with Poisson noise, the loss of Algorithm 1 falls monotonically over 500 iterations (from about 1.9e6 to about 0.52e6, read from the plot). No recovery numbers are given under noise.
- Assumptions in the test: exponential positive entries, "a portion of randomly selected elements" set to zero, columns rescaled to sum to 1. The paper's rule of thumb is that each column needs at least K - 1 = 9 zeros, so it expects identifiability below 90% density.

## Reproducible here

- Fig. 3 at the paper's size runs on one CPU core: our development slice took 0.10 to 0.26 s per trial (40 trials, 9.1 s in total, results/baseline/dev-trials.jsonl).
- Fig. 4 is not reproduced in this package: lambda, the core distribution and the noise level are not given.
- No code or outputs are released, so every number here comes from a reimplementation (src/ntd_volume.py) with the assumptions listed in BASELINE_FIDELITY.md.

## Weakness

- The x-axis of Fig. 3 is density, but the mechanism the paper names is the zero pattern of each column. "A portion of randomly selected elements" does not say whether zeros are placed per column or per matrix. Under independent zeroing, the chance that all 30 columns have at least 9 zeros is 0.43 at density 0.85 and below 1e-4 at 0.90 (binomial calculation in src/ntd_volume.py, zero_bound), so the reported 0.98 at 0.90 cannot come from independent zeroing with this algorithm.
- On our development slice the transition sits lower than in the paper even with exactly round((1 - density) x 100) zeros in every column: 5 of 5 successes at density 0.70, 0 of 5 at 0.80, 0.85 and 0.90. In all 20 failed trials from 0.80 to 0.95 the volume step returned a factor with a larger volume than the true factor in at least one mode, so the criterion, not the optimizer, picked the wrong answer in those trials.
- The error metric behind the 1e-5 threshold is not defined; on our slice the relative Frobenius and maximum-entry rules agree on all 40 trials, because errors are either near 1e-12 or above 1e-2.
- Fig. 3 scores the initialization only, not Algorithm 1, and the text calls the method Frank-Wolfe twice while Algorithm 1 is successive convex approximation.

## Prior work

- Not searched (quick depth). Closest work met in the reading: reference [21] of the paper (Huang, Fu and Sidiropoulos, NeurIPS 2016, AnchorFree), which supplies the per-factor volume step, and reference [18], which the paper cites for the observation that sparse factors satisfy the sufficiently scattered condition with high probability. Neither was read in this package, so whether either reports the density at which random sparse factors stop being sufficiently scattered at I = 100, K = 10 is unknown.

## Outcomes

- Useful: a sealed run on fresh seeds that locates the transition under a stated zero pattern and says whether failures are criterion failures (returned volume larger than the truth) or optimizer failures (smaller), with a restart control on the same instances.
- Tie: the restart control changes success by at most 0.10 at densities 0.80 and 0.85, which would mean extra optimization does not move the transition.
- Failure: more than 5% of trials in a cell raise errors, or the mechanism check fails (returned columns with fewer than 9 near-zero entries), which would mean the reimplementation does not do what this design assumes.
