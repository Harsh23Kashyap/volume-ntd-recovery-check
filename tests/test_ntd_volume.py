import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import ntd_volume as nv  # noqa: E402
import run_extension  # noqa: E402
from prt import integrity  # noqa: E402


def test_per_column_zero_count_and_unit_sums():
    U = nv.make_factor(100, 10, 0.85, np.random.default_rng(0), "per_column")
    assert ((U == 0).sum(axis=0) == 15).all()
    assert np.allclose(U.sum(axis=0), 1.0)
    assert (U >= 0).all()


def test_bernoulli_unit_sums():
    U = nv.make_factor(100, 10, 0.7, np.random.default_rng(1), "bernoulli")
    assert np.allclose(U.sum(axis=0), 1.0)


def test_volume_step_recovers_separable_factor():
    rng = np.random.default_rng(2)
    K = 6
    U = np.vstack([np.eye(K), rng.exponential(size=(30, K))])
    U /= U.sum(axis=0)
    Q = np.linalg.qr(U @ rng.standard_normal((K, K)))[0]
    U_est, _ = nv.volume_step(Q, rng)
    rel, max_abs, _ = nv.match_error(U, U_est)
    assert rel < 1e-8 and max_abs < 1e-8


def test_zero_bound_limits():
    assert nv.zero_bound(100, 10, 0.5) > 0.999
    assert nv.zero_bound(100, 10, 0.95) < 1e-6


def test_trial_at_low_density_succeeds():
    r = nv.run_trial("test", 100, 10, 0.5, "per_column", 0)
    assert r["success"] and r["count_ok"]
    assert min(r["est_near_zero_min"]) >= 9


def test_trial_streams_are_disjoint():
    a = nv.trial_rng("dev", 10, 0.8, "per_column", 0).random(3)
    b = nv.trial_rng("test", 10, 0.8, "per_column", 0).random(3)
    assert not np.allclose(a, b)


def test_runner_refuses_without_seal(tmp_path):
    assert run_extension.main(str(tmp_path)) == 2
    assert not (tmp_path / "results" / "extension").exists()


def test_runner_refuses_changed_seal(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("v1\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    (tmp_path / "PROTOCOL.md").write_text("v2\n")
    assert run_extension.main(str(tmp_path)) == 2


def test_runner_refuses_to_overwrite(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("v1\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    run_dir = tmp_path / "results" / "extension" / "run-1"
    run_dir.mkdir(parents=True)
    (run_dir / "trials.jsonl").write_text("kept\n")
    assert run_extension.main(str(tmp_path)) == 3
    assert (run_dir / "trials.jsonl").read_text() == "kept\n"


def test_seal_refuses_second_seal(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("v1\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    with pytest.raises(FileExistsError):
        integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    assert json.loads((tmp_path / "results" / "freeze.json").read_text())["files"]
