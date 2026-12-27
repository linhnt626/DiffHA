import numpy as np
import torch

from diffha.anfis import FuzzyNet
from diffha.conformal import cal_scores_norm, hcp_threshold, lac_sets, min_cal_subjects, norm_sets, subject_mean


def test_min_subjects():
    assert [min_cal_subjects(a) for a in (0.05, 0.1, 0.2)] == [19, 9, 4]


def test_threshold_infinite_when_too_few_subjects():
    s = np.random.default_rng(0).random(60)
    sub = np.repeat(np.arange(3), 20)  # K=3 < 9 for alpha=0.1
    assert hcp_threshold(s, sub, 0.1) == float("inf")


def _sim(rng, K, n_per):
    # subject effect + noise; the score is exchangeable across subjects
    return np.concatenate([rng.normal(rng.normal(0, 1), 1, n_per) for _ in range(K)]), np.repeat(np.arange(K), n_per)


def test_hcp_coverage_simulation():
    rng = np.random.default_rng(1)
    for alpha, K in ((0.2, 12), (0.1, 20)):
        cov = []
        for _ in range(1500):
            s, sub = _sim(rng, K, 6)
            T = hcp_threshold(s, sub, alpha)
            st, _ = _sim(rng, 1, 6)
            cov.append(float((st <= T).mean()))
        # marginal guarantee with Monte Carlo slack
        assert np.mean(cov) >= 1 - alpha - 0.02, (alpha, np.mean(cov))


def test_norm_score_consistent_with_sets():
    rng = np.random.default_rng(2)
    p = rng.dirichlet(np.ones(4), 50)
    y = rng.integers(0, 4, 50)
    F = rng.random(50)
    s = cal_scores_norm(p, y, F, 0.5)
    T = float(np.quantile(s, 0.8))
    sets = norm_sets(p, F, 0.5, T)
    # y in set iff its own score <= T
    assert np.array_equal(sets[np.arange(50), y], s <= T)
    assert np.array_equal(norm_sets(p, F, 0.0, T), lac_sets(p, T))


def test_fuzziness_ha_ord2_and_uniform():
    torch.manual_seed(0)
    x = torch.rand(32, 5)
    for mf in ("ha", "ord2", "uniform"):
        m = FuzzyNet(mf, 5, 3, "rules", n_rules=20)
        for kind in ("width", "entropy"):
            f = m.fuzziness(x, kind)
            assert f.shape == (32,) and torch.isfinite(f).all() and (f >= 0).all()
    u = FuzzyNet("uniform", 5, 3, "rules", n_rules=20).fuzziness(x, "width")
    assert u.std() < 0.05  # uniform partition: near-constant widths
    try:
        FuzzyNet("gauss", 5, 3, "rules", n_rules=20).fuzziness(x)
        raise AssertionError
    except ValueError:
        pass


def test_subject_mean_weights_subjects_equally():
    v = np.array([1, 1, 1, 1, 0.0])
    sub = np.array([0, 0, 0, 0, 1])
    assert subject_mean(v, sub) == 0.5
