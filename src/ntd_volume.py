"""Noiseless recovery test for volume-regularized nonnegative Tucker (Sun and Huang, ICASSP 2023, Fig. 3).

Reimplemented from the paper text. Pipeline per trial: draw factors and core, form X = G x1 U1 x2 U2 x3 U3,
take each mode's column space from the unfolding, run a max-volume step per factor, match columns with the
Hungarian algorithm and score the error.
"""
import time

import numpy as np
from scipy.optimize import linear_sum_assignment, linprog
from scipy.stats import binom

PATTERNS = ("per_column", "bernoulli")
STREAMS = {"dev": 1, "eval": 2, "test": 3}


def trial_rng(stream, K, density, pattern, trial):
    entropy = [STREAMS[stream], K, int(round(density * 1000)), PATTERNS.index(pattern), trial]
    return np.random.default_rng(np.random.SeedSequence(entropy))


def make_factor(I, K, density, rng, pattern):
    U = rng.exponential(1.0, size=(I, K))
    if pattern == "per_column":
        z = int(round((1.0 - density) * I))
        for k in range(K):
            U[rng.choice(I, size=z, replace=False), k] = 0.0
    elif pattern == "bernoulli":
        U[rng.random((I, K)) >= density] = 0.0
    else:
        raise ValueError(pattern)
    sums = U.sum(axis=0)
    if np.any(sums == 0):
        raise ValueError("all-zero column")
    return U / sums


def tucker3(G, Us):
    return np.einsum("abc,ia,jb,kc->ijk", G, Us[0], Us[1], Us[2], optimize=True)


def mode_basis(X, mode, K):
    Xn = np.moveaxis(X, mode, 0).reshape(X.shape[mode], -1)
    # macOS BLAS raises floating-point flags on finite matmul outputs here, so check finiteness instead
    with np.errstate(all="ignore"):
        S = Xn @ Xn.T
    if not np.isfinite(S).all():
        raise FloatingPointError("non-finite Gram matrix")
    w, V = np.linalg.eigh(S)
    return V[:, np.argsort(w)[::-1][:K]]


def column_cofactors(M, k):
    """Coefficients a with det(M) = a @ M[:, k], rescaled by a positive constant to avoid underflow."""
    K = M.shape[0]
    Mk = np.delete(M, k, axis=1)
    signs, logs = np.empty(K), np.empty(K)
    for i in range(K):
        signs[i], logs[i] = np.linalg.slogdet(np.delete(Mk, i, axis=0))
    parity = np.array([(-1.0) ** (i + k) for i in range(K)])
    return parity * signs * np.exp(logs - logs.max())


def volume_step(Q, rng, max_sweeps=200, tol=1e-12, restarts=1):
    """Best of `restarts` runs of the column-wise max-volume ascent; returns (U, sweeps of the kept run)."""
    best = None
    for _ in range(restarts):
        U, sweeps = _volume_ascent(Q, rng, max_sweeps, tol)
        with np.errstate(all="ignore"):
            ld = np.linalg.slogdet(Q.T @ U)[1]
        if best is None or ld > best[0]:
            best = (ld, U, sweeps)
    return best[1], best[2]


def _volume_ascent(Q, rng, max_sweeps, tol):
    """Maximize |det M| subject to Q M >= 0 and unit column sums of Q M, one column (two LPs) at a time.

    det M is linear in each column, so each column update is max and min of a linear function over the
    polytope {m : Q m >= 0, 1^T Q m = 1}; the larger absolute value is kept.
    """
    I, K = Q.shape
    M = rng.standard_normal((K, K))
    A_ub, b_ub = -Q, np.zeros(I)
    A_eq, b_eq = Q.sum(axis=0)[None, :], np.array([1.0])
    prev = -np.inf
    sweeps = 0
    for sweeps in range(1, max_sweeps + 1):
        for k in range(K):
            a = column_cofactors(M, k)
            best, best_val = None, -np.inf
            for sign in (1.0, -1.0):
                res = linprog(-sign * a, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                              bounds=[(None, None)] * K, method="highs")
                if res.status == 0 and abs(a @ res.x) > best_val:
                    best, best_val = res.x, abs(a @ res.x)
            if best is None:
                raise RuntimeError("column LP infeasible")
            M[:, k] = best
        logdet = np.linalg.slogdet(M)[1]
        if logdet - prev < tol * max(1.0, abs(logdet)):
            break
        prev = logdet
    with np.errstate(all="ignore"):
        U = Q @ M
    if not np.isfinite(U).all():
        raise FloatingPointError("non-finite factor")
    return U, sweeps


def match_error(U_true, U_est):
    cost = ((U_true[:, :, None] - U_est[:, None, :]) ** 2).sum(axis=0)
    rows, cols = linear_sum_assignment(cost)
    P = U_est[:, cols[np.argsort(rows)]]
    rel_fro = np.linalg.norm(U_true - P) / np.linalg.norm(U_true)
    max_abs = np.abs(U_true - P).max()
    return float(rel_fro), float(max_abs), P


def zero_bound(I, K, density, modes=3):
    """Upper bound on success under Bernoulli zeroing: every column needs at least K - 1 zeros."""
    return float(binom.sf(K - 2, I, 1.0 - density) ** (modes * K))


def run_trial(stream, I, K, density, pattern, trial, threshold=1e-5, near_zero=1e-9, restarts=1):
    t0 = time.perf_counter()
    rng = trial_rng(stream, K, density, pattern, trial)
    Us = [make_factor(I, K, density, rng, pattern) for _ in range(3)]
    G = rng.uniform(0.0, 1.0, size=(K, K, K))
    X = tucker3(G, Us)
    errs, maxabs, sweeps, true_zero_min, est_vertex_min, ld_true, ld_est = [], [], [], [], [], [], []
    for n in range(3):
        Q = mode_basis(X, n, K)
        U_est, s = volume_step(Q, rng, restarts=restarts)
        e, m, P = match_error(Us[n], U_est)
        with np.errstate(all="ignore"):
            M_true, M_est = Q.T @ Us[n], Q.T @ U_est
        ld_true.append(float(np.linalg.slogdet(M_true)[1]))
        ld_est.append(float(np.linalg.slogdet(M_est)[1]))
        errs.append(e)
        maxabs.append(m)
        sweeps.append(s)
        true_zero_min.append(int((Us[n] == 0).sum(axis=0).min()))
        est_vertex_min.append(int((np.abs(P) < near_zero).sum(axis=0).min()))
    return {
        "stream": stream, "I": I, "K": K, "density": density, "pattern": pattern, "trial": trial,
        "restarts": restarts, "logdet_true": ld_true, "logdet_est": ld_est,
        "rel_fro": errs, "max_abs": maxabs, "sweeps": sweeps,
        "true_zero_min": true_zero_min, "est_near_zero_min": est_vertex_min,
        "count_ok": bool(min(true_zero_min) >= K - 1),
        "success": bool(max(errs) < threshold),
        "success_max_abs": bool(max(maxabs) < threshold),
        "seconds": round(time.perf_counter() - t0, 3),
    }
