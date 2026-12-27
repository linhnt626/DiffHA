import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from diffha.leakage import column_auc, niche_impurity, oracle_impurity, purity_matrix


@pytest.fixture(scope="module")
def data():
    rng = np.random.default_rng(0)
    c = rng.integers(0, 2, (1500, 4)).astype(np.float32)
    pure = c * 0.9 + 0.05 * rng.random(c.shape)
    # every representation also encodes all the other concepts
    code = c @ np.array([1, 2, 4, 8]) / 16
    leaky = np.stack([0.5 * c[:, i] + 0.5 * code for i in range(4)], 1)
    return c, pure.astype(np.float32), leaky.astype(np.float32)


def test_column_auc_matches_sklearn_with_ties():
    rng = np.random.default_rng(1)
    s, y = rng.integers(0, 4, (200, 3)).astype(float), rng.integers(0, 2, (200, 3))
    assert column_auc(s, y) == pytest.approx([roc_auc_score(y[:, j], s[:, j]) for j in range(3)])


def test_purity_diagonal_high_offdiagonal_chance(data):
    c, pure, _ = data
    p = purity_matrix(pure, c, epochs=15)
    assert np.diag(p).min() > 0.99
    assert abs(p[~np.eye(4, dtype=bool)] - 0.5).max() < 0.1


def test_scores_rank_leaky_above_pure(data):
    c, pure, leaky = data
    assert oracle_impurity(pure, c, epochs=15) < 0.1 < oracle_impurity(leaky, c, epochs=15)


def test_niche_impurity_detects_distributed_information(data):
    c, pure, _ = data
    hadamard = np.array([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]], dtype=np.float32)
    mixed = (c @ hadamard) / 4  # every representation correlates equally (|rho| = 0.5) with every concept
    assert niche_impurity(pure, c, max_iter=200) + 0.1 < niche_impurity(mixed, c, max_iter=200)


def test_multidimensional_representation(data):
    c, _, _ = data
    onehot = np.stack([1 - c, c], -1)
    assert oracle_impurity(onehot, c, epochs=15) < 0.1


def test_scores_do_not_depend_on_the_scale_of_a_lossless_representation(data):
    c, _, _ = data
    squeezed = 0.45 + 0.1 * c  # same information as c, narrow range
    assert oracle_impurity(squeezed, c) == pytest.approx(0.0, abs=0.01)
    assert niche_impurity(squeezed, c, max_iter=200) == pytest.approx(niche_impurity(c, c, max_iter=200), abs=0.01)
