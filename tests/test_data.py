import numpy as np

from unimib_missing_fall.data import apply_standardization, standardize_train_stats, synthetic_unimib_like


def test_synthetic_data_shape():
    data = synthetic_unimib_like(n_samples=32, seed=123)
    data.validate()
    assert data.x.shape == (32, 151, 3)
    assert data.y.min() >= 0
    assert data.y.max() < 17


def test_standardization_stats_use_train_split_only():
    x = np.zeros((4, 2, 1), dtype=np.float32)
    x[:2] = 1.0
    x[2:] = 100.0
    train_idx = np.array([0, 1])

    mean, std = standardize_train_stats(x[train_idx])
    standardized = apply_standardization(x, mean, std)

    assert float(mean.reshape(-1)[0]) == 1.0
    assert float(std.reshape(-1)[0]) == 1.0
    assert np.allclose(standardized[train_idx], 0.0)
    assert not np.allclose(standardized[np.array([2, 3])], 0.0)
