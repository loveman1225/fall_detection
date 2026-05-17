import numpy as np

from unimib_missing_fall.imputation import impute


def test_linear_imputation_fills_gap_between_observations():
    x = np.arange(5, dtype=np.float32).reshape(1, 5, 1)
    mask = np.ones_like(x)
    mask[:, 2, :] = 0
    x_missing = x.copy()
    x_missing[mask == 0] = 0
    filled = impute(x_missing, mask, "linear")
    assert filled[0, 2, 0] == 2
