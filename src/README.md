# src

`ntd_volume.py`: our reimplementation of the paper's Fig. 3 setting. It draws the factors and core, builds the noiseless tensor, runs the per-factor max-volume step as a sequence of linear programs (scipy), matches columns with the Hungarian algorithm and scores the relative Frobenius and maximum-entry errors. It is sealed in results/freeze.json, so do not edit it.
