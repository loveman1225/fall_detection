from unimib_missing_fall.data import synthetic_unimib_like


def test_synthetic_data_shape():
    data = synthetic_unimib_like(n_samples=32, seed=123)
    data.validate()
    assert data.x.shape == (32, 151, 3)
    assert data.y.min() >= 0
    assert data.y.max() < 17
