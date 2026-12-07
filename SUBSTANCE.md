# Substance

## What an expert learns

On this reimplementation of the Fig. 3 setting, the max-volume step stops recovering the factors between density 0.70 (37 of 39) and 0.80 (1 of 39), even though every column still has at least 9 zeros, and because the wrong factor had a larger volume than the true one in 155 of 155 failures, 10 restarts do not help (1 of 39 at 0.80).

## Strongest objection

This is a reimplementation built from the paper's text. The volume step follows the paper's description, not reference [21], and how zeros are placed, the factor distribution and the error rule are assumptions. A different generator, for example one that makes the factors more scattered at the same density, could move the transition back toward the paper's 0.90. The certificate shows that our criterion picks a wrong factor on our instances. It does not show that the paper's instances behave the same way.

## Auditor verdict

Accept. The question, a pre-registered primary of 1 of 39 at density 0.80 against the paper's 1.0, a restart control (1 of 39 with 10 restarts, 0 discordant pairs) and a certificate (155 of 155 failures with a larger log-volume than the truth) are each traced to results/extension-analysis-run-1.json, checked by a separately written validator (20 of 20) and matched by a clean rerun (390 of 390 flags). The finding is framed as a difference in setup, not as an error in the paper, which is what the evidence supports. Not thin.
