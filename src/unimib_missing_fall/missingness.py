"""Missingness simulation protocols for sensor time series."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MissingnessConfig:
    kind: str = "mixed"
    rate: float = 0.3
    block_min: int = 8
    block_max: int = 35


def apply_missingness(
    x: np.ndarray,
    config: MissingnessConfig,
    seed: int | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Return incomplete data and binary observation mask.

    mask is 1 for observed values and 0 for missing values.
    """

    rng = np.random.default_rng(seed)
    mask = np.ones_like(x, dtype=np.float32)
    if config.rate <= 0:
        return x.astype(np.float32), mask
    if not 0 <= config.rate < 1:
        raise ValueError("missing rate must be in [0, 1)")

    if config.kind == "point":
        mask = _point_mask(x.shape, config.rate, rng)
    elif config.kind == "block":
        mask = _block_mask(x.shape, config.rate, config.block_min, config.block_max, rng)
    elif config.kind == "channel":
        mask = _channel_mask(x.shape, config.rate, rng)
    elif config.kind == "mixed":
        mask = _mixed_mask(x.shape, config, rng)
    else:
        raise ValueError(f"unknown missingness kind: {config.kind}")

    x_missing = x.astype(np.float32).copy()
    x_missing[mask == 0] = 0.0
    return x_missing, mask.astype(np.float32)


def _point_mask(shape: tuple[int, ...], rate: float, rng: np.random.Generator) -> np.ndarray:
    return (rng.random(shape) >= rate).astype(np.float32)


def _block_mask(
    shape: tuple[int, int, int],
    rate: float,
    block_min: int,
    block_max: int,
    rng: np.random.Generator,
) -> np.ndarray:
    n, t, c = shape
    mask = np.ones(shape, dtype=np.float32)
    target_missing = int(round(t * c * rate))
    block_min = max(1, min(block_min, t))
    block_max = max(block_min, min(block_max, t))
    for i in range(n):
        missing = 0
        attempts = 0
        while missing < target_missing and attempts < 128:
            length = int(rng.integers(block_min, block_max + 1))
            start = int(rng.integers(0, max(1, t - length + 1)))
            channel = int(rng.integers(0, c))
            before = mask[i].sum()
            mask[i, start : start + length, channel] = 0
            missing = int(t * c - mask[i].sum())
            if mask[i].sum() == before:
                attempts += 1
    return mask


def _channel_mask(shape: tuple[int, int, int], rate: float, rng: np.random.Generator) -> np.ndarray:
    n, t, c = shape
    mask = np.ones(shape, dtype=np.float32)
    full_channel_prob = min(rate * c, 1.0)
    for i in range(n):
        if rng.random() < full_channel_prob:
            channel = int(rng.integers(0, c))
            mask[i, :, channel] = 0
        residual = max(0.0, rate - (1.0 / c if mask[i].mean() < 1.0 else 0.0))
        if residual > 0:
            mask[i] *= (rng.random((t, c)) >= residual).astype(np.float32)
    return mask


def _mixed_mask(
    shape: tuple[int, int, int],
    config: MissingnessConfig,
    rng: np.random.Generator,
) -> np.ndarray:
    point_rate = config.rate * 0.4
    block_rate = config.rate * 0.4
    channel_rate = config.rate * 0.2
    mask = _point_mask(shape, point_rate, rng)
    mask *= _block_mask(shape, block_rate, config.block_min, config.block_max, rng)
    mask *= _channel_mask(shape, channel_rate, rng)
    return mask.astype(np.float32)
