# Ideas

## Candidates

1. Locate the recovery transition at the paper's size on fresh seeds, and split failures into criterion failures and optimizer failures with a volume certificate (compare the returned factor's log-volume with the true factor's), using a 10-restart arm as the control. Cost: about 4 minutes of CPU by estimate.
2. Zero pattern: compare per-column zero placement with independent per-entry zeroing at the same density, against the binomial bound that every column needs at least K - 1 zeros. Cost: minutes.
3. Score Algorithm 1 (the successive convex approximation loop) instead of the initialization alone, noiseless, near the transition. Needs Algorithm 1 implemented and tested first; not feasible in this stage's time box.
4. Noise: measure factor recovery error under Poisson noise with lambda = 0 against lambda > 0, the claim the paper makes without numbers. Needs Algorithm 1 and a lambda choice the paper does not give.
5. Scale: vary K at I = 100 (K = 5 and K = 15) and check whether the transition moves with the count of zeros per column. Cost: minutes, but adds a second axis to a design that does not yet match the paper on one.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Huang, Fu and Sidiropoulos, "Anchor-free correlated topic modeling: Identifiability and algorithm", NeurIPS 2016 (reference [21] of the paper), which introduced the per-factor volume step used here. Candidates 1 and 2 test the evaluation of the chosen paper, not a new method, so novelty rests only on whether anyone has reported the transition location for this criterion at I = 100, K = 10; that was not checked.

## Chosen hypothesis

Candidate 1, with candidate 2 as a secondary arm.

- Mechanism: the max-volume criterion recovers a factor only when its rows are scattered enough that no other feasible factor in the same column space has a larger volume. The count rule (at least 9 zeros per column) is necessary but far from enough. On the development slice, every failure at density 0.80 and above came with a feasible factor of larger volume than the truth.
- Hypothesis: with per-column zeros, I = 100, K = 10 and noiseless data, success on fresh seeds is at least 0.90 at density 0.70 and at most 0.10 at density 0.80, although every column has 30 and 20 zeros there, well above the 9 the count rule needs. In at least 90% of failed trials, the returned factor has a larger log-volume than the truth in at least one mode, and 10 restarts change success by at most 0.10.
- Outcomes that can be told apart:
  - Supported: both success conditions hold and the certificate share is at least 0.90.
  - Optimizer, not criterion: the certificate share is below 0.50, or restarts raise success by more than 0.10 with at least 6 one-directional discordant pairs.
  - The paper's curve holds on our pipeline: success at least 0.90 at densities 0.80 and 0.85.
  - Anything else is inconclusive and is reported as such.
