# Paper selection

Checked 2026-12-02. Speed rule for this package: shortlist at most 2 papers and take the first that passes the feasibility gate (CPU-only Apple laptop, free pip tools, public or synthetic data, primary experiment under about 15 minutes per run). Candidate 1 passed, so candidate 2 was only screened for authorship and access.

## Candidate 1: Volume-Regularized Nonnegative Tucker Decomposition with Identifiability Guarantees

- Venue and year: IEEE ICASSP 2023, pages 1 to 5 (OpenAlex record), DOI 10.1109/ICASSP49357.2023.10096076.
- Authors: Yuchen Sun and Kejun Huang. Huang is author 2 of 2, the senior author. Affiliation line in the author manuscript: "Department of CISE, University of Florida, Gainesville, FL 32611". OpenAlex lists both authors at the University of Florida.
- Open access: NIH author manuscript NIHMS1986151, PMC11110042, https://pmc.ncbi.nlm.nih.gov/articles/PMC11110042/ (accepted version). Rights line in the manuscript record: "This file is available for text mining. It may also be used consistent with the principles of fair use under the copyright law."
- Code: none released. The professor's code page (https://cise.ufl.edu/~kejun/code.html) lists only AO-ADMM from 2016, so there is no LICENSE file to read. The method will be reimplemented from the paper.
- Data: synthetic, generated as Section 3 of the paper describes. No license applies.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass. Full text as JATS XML and all 5 figure images were downloaded.
  - Artifact: pass by reimplementation in numpy and scipy.
  - Data: pass (synthetic).
  - Compute fit: pass by estimate, unrun. Each trial is a noiseless 100 x 100 x 100 tensor with multilinear rank 10. The paper's initialization is an orthonormal Tucker fit (HOOI or HOQRI) followed by the volume step of its reference [21] on each factor. That step reduces to small linear programs with 10 variables and about 100 constraints (scipy HiGHS), and the permutation is matched with scipy's Hungarian solver. Estimated at a few seconds per trial on one core.
  - Scale: the paper runs 100 trials at each latent density from 50% to 95%. Running 20 trials per density at the paper's tensor size is estimated to finish within 15 minutes; the drop from near 1 at 90% to 0 at 95% should still be visible with 20 trials. Both numbers are estimates and have not been run.
- Substance scores (total 80 of 100):
  - Scientific value 22 of 30: an identifiability result for nonnegative Tucker under the sufficiently scattered condition, with the proof left to a journal version.
  - Centrality 23 of 25: identifiability of nonnegative factorization and tensor decomposition is the first topic on his research page.
  - Headroom 16 of 20: the noiseless test evaluates only the initialization, the recovery error is not defined, and the noisy case reports a loss curve with no recovery numbers.
  - Scale invariance 12 of 15: the paper's rule of thumb ties the threshold to the factor size (each column needs at least K minus 1 zeros), so the transition can be checked at the paper's size with fewer trials.
  - Application and fit 7 of 10: synthetic data only, which suits a numpy study but says nothing about real tensors.

## Candidate 2: Identifiable Bounded Component Analysis via Minimum Volume Enclosing Parallelotope

- Venue and year: IEEE ICASSP 2023, DOI 10.1109/ICASSP49357.2023.10095905.
- Authors: Jingzhou Hu and Kejun Huang. Huang is author 2 of 2. Affiliation line in the author manuscript: "Department of CISE, University of Florida, Gainesville, FL 32611".
- Open access: NIH author manuscript NIHMS1986153, PMC11110040, https://pmc.ncbi.nlm.nih.gov/articles/PMC11110040/, same rights line as candidate 1.
- Code: none released; no LICENSE file exists. Data: synthetic (100 samples of 10 sources drawn from the box [-1, 1] in each coordinate).
- Feasibility gate: authorship pass, access pass. Artifact, compute and scale were not assessed because candidate 1 passed first. The method is a Frank-Wolfe loop that solves one linear program per iteration (Algorithm 1 of that paper).
- Substance scores from its abstract and Section 4 only (total 71 of 100): scientific value 20 of 30, centrality 20 of 25, headroom 13 of 20, scale invariance 12 of 15, application and fit 6 of 10.

## Chosen paper

Chosen paper: Volume-Regularized Nonnegative Tucker Decomposition with Identifiability Guarantees (Sun and Huang, ICASSP 2023).

Why it won: it was the first candidate checked and it passed every gate item. Its primary result, Fig. 3 (probability of exact recovery against latent density, 100 trials per density), is a numpy and scipy experiment on synthetic data with no timing component. It sits in the professor's main line of work. Its evaluation leaves specific gaps to test: only the initialization is scored, the error measure behind the 1e-5 success threshold is not defined, and the effect of the volume term under noise is deferred to a journal version.

Result to reproduce: Fig. 3. Read from the plot, success is 1 from 50% to 85% density, about 0.98 at 90% and 0 at 95%.
