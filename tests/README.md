# tests

`test_ntd_volume.py`: 10 unit tests: zero counts and unit column sums for both zero patterns, the volume step on a separable factor, the zero-bound limits, one full trial at low density, disjoint random streams, and the runner refusing to start without a seal, with a changed seal, or over existing outputs, plus the seal refusing a second seal. Run with `environment/.venv/bin/python -m pytest -q tests` from the package folder.
