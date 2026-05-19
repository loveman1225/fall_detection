import numpy as np

from unimib_missing_fall.missingness import MissingnessConfig, apply_missingness


def test_point_missingness_shape_and_mask_ratio():
    x = np.ones((20, 151, 3), dtype=np.float32)
    x_missing, mask = apply_missingness(x, MissingnessConfig(kind="point", rate=0.3), seed=1)
    assert x_missing.shape == x.shape
    assert mask.shape == x.shape
    assert 0.22 < 1.0 - mask.mean() < 0.38
    assert np.all(x_missing[mask == 0] == 0)


def test_block_missingness_creates_missing_values():
    x = np.ones((4, 151, 3), dtype=np.float32)
    _, mask = apply_missingness(x, MissingnessConfig(kind="block", rate=0.2), seed=2)
    assert mask.min() == 0
    assert mask.max() == 1


def test_default_protocol_matches_legacy_channel_behavior():
    x = np.ones((128, 151, 3), dtype=np.float32)

    _, default_mask = apply_missingness(x, MissingnessConfig(kind="channel", rate=0.6), seed=3)
    _, legacy_mask = apply_missingness(x, MissingnessConfig(kind="channel", rate=0.6, protocol="legacy"), seed=3)

    assert np.array_equal(default_mask, legacy_mask)


def test_calibrated_channel_missingness_rate_is_close_to_nominal():
    x = np.ones((2048, 151, 3), dtype=np.float32)

    _, mask = apply_missingness(x, MissingnessConfig(kind="channel", rate=0.6, protocol="calibrated"), seed=4)

    assert abs((1.0 - mask.mean()) - 0.6) < 0.03


def test_calibrated_mixed_missingness_rate_is_close_to_nominal():
    x = np.ones((2048, 151, 3), dtype=np.float32)

    for rate in (0.1, 0.3, 0.6):
        _, mask = apply_missingness(x, MissingnessConfig(kind="mixed", rate=rate, protocol="calibrated"), seed=5)
        assert abs((1.0 - mask.mean()) - rate) < 0.03
