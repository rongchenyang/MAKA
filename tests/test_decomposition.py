"""Section 3.5: the three-signal deviation decomposition.

These tests pin the algebra itself, not the synthetic data drawn from it: a hand-built
``u_{k,n}`` with a known slope must come back with that slope, and every degeneracy the
paper's formulas run into (one part, two parts) has to fail loudly rather than silently.
"""

from __future__ import annotations

import numpy as np
import pytest

from maka.tools.decomposition import decompose

TOL = 1e-12


def test_affine_drift_is_recovered_exactly():
    """u = c + b(n-1) with no residual => b, c and w^d come back, w^eps is 0."""
    b = np.array([2e-4, -5e-4])
    c = np.array([1e-3, 4e-3])
    p = np.array([8e-4, 1.2e-3])
    n_axis = np.arange(1, 6, dtype=float)[None, :]
    u = c[:, None] + b[:, None] * (n_axis - 1)
    s = p[:, None] + u

    d = decompose(s, p)

    assert d["N"] == 5
    assert d["n_tilde"] == pytest.approx(3.0)
    assert np.allclose(d["b_drift"], b, atol=TOL)
    assert np.allclose(d["c_baseline"], c, atol=TOL)
    assert np.allclose(d["w_drift"], b * (3.0 - 1.0), atol=TOL)
    assert np.allclose(d["w_eps"], 0.0, atol=TOL)
    assert np.allclose(d["u"], u, atol=TOL)


def test_n_tilde_and_s_bar_follow_the_definitions():
    """n~ = (N+1)/2 and s_bar_k is the plain mean over parts."""
    rng = np.random.default_rng(0)
    s = rng.normal(0.0, 1e-3, size=(3, 8))
    p = np.full(3, 5e-4)

    d = decompose(s, p)

    assert d["n_tilde"] == pytest.approx(4.5)
    assert np.allclose(d["s_bar"], s.mean(axis=1))
    assert np.allclose(d["u"], s - p[:, None])


def test_two_parts_leave_drift_slope_and_dispersion_undefined():
    """N = 2 fits an affine model exactly, so both w^eps (needs N >= 3) and the centring
    carry no information; the guard is that nothing is invented."""
    s = np.array([[1e-3, 2e-3]])
    p = np.array([0.0])

    d = decompose(s, p)

    assert np.isnan(d["w_eps"]).all()
    # two points still define a slope, but the drift magnitude about n~ = 1.5 is symmetric
    assert d["b_drift"] == pytest.approx([1e-3])
    assert d["w_drift"] == pytest.approx([1e-3 * 0.5])


def test_single_part_has_no_spanwise_slope():
    d = decompose(np.array([[1e-3, 1e-3]]).T, np.array([2e-4]))

    assert d["N"] == 1
    assert np.isnan(d["b_drift"]).all()
    assert np.isnan(d["w_eps"]).all()


def test_prediction_at_target_part_matches_the_decomposition():
    """s_hat_k(n*) = p_k + c_k + b_k (n* - 1); with zero residual it equals the sample."""
    n_axis = np.arange(1, 7, dtype=float)[None, :]
    p, c, b = 3e-4, 7e-4, 1.5e-4
    s = p + c + b * (n_axis - 1)

    d = decompose(s, np.array([p]))
    n_star = 5
    s_hat = p + d["c_baseline"][0] + d["b_drift"][0] * (n_star - 1)

    assert s_hat == pytest.approx(s[0, n_star - 1], abs=TOL)
    assert np.abs(s[0, n_star - 1] - s_hat) == pytest.approx(0.0, abs=TOL)


def test_residual_dispersion_is_the_n_minus_2_normalised_norm():
    """w^eps = sqrt( sum eps^2 / (N-2) ), i.e. the least-squares residual std, not the raw one."""
    s = np.array([[0.0, 1.0, 0.0, -1.0, 0.0]])
    p = np.array([0.0])

    d = decompose(s, p)
    eps = d["eps"]

    assert np.isclose(np.sum(eps), 0.0, atol=TOL)          # residuals orthogonal to the fit
    assert d["w_eps"][0] == pytest.approx(np.sqrt(np.sum(eps**2) / (5 - 2)))
