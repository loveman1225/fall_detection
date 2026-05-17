"""Simple imputation baselines for incomplete accelerometer windows."""

from __future__ import annotations

import numpy as np


def impute(x_missing: np.ndarray, mask: np.ndarray, method: str, train_channel_mean: np.ndarray | None = None) -> np.ndarray:
    if method == "zero":
        return x_missing.astype(np.float32)
    if method == "mean":
        if train_channel_mean is None:
            observed_sum = (x_missing * mask).sum(axis=(0, 1), keepdims=True)
            observed_count = mask.sum(axis=(0, 1), keepdims=True).clip(min=1.0)
            train_channel_mean = observed_sum / observed_count
        return np.where(mask == 1, x_missing, train_channel_mean).astype(np.float32)
    if method == "linear":
        return _linear_interpolate(x_missing, mask)
    raise ValueError(f"unknown imputation method: {method}")


def _linear_interpolate(x_missing: np.ndarray, mask: np.ndarray) -> np.ndarray:
    out = x_missing.astype(np.float32).copy()
    n, t, c = out.shape
    grid = np.arange(t)
    for i in range(n):
        for channel in range(c):
            observed = mask[i, :, channel].astype(bool)
            if observed.all():
                continue
            if not observed.any():
                out[i, :, channel] = 0.0
                continue
            out[i, ~observed, channel] = np.interp(grid[~observed], grid[observed], out[i, observed, channel])
    return out


def flatten_windows(x: np.ndarray) -> np.ndarray:
    return x.reshape(x.shape[0], -1)
