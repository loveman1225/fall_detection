"""Deterministic seed derivation for missingness evaluations."""

from __future__ import annotations


KIND_OFFSETS = {
    "point": 100_000,
    "block": 200_000,
    "channel": 300_000,
    "mixed": 400_000,
}


def missingness_eval_seed(base_seed: int, kind: str, rate: float) -> int:
    """Derive a stable mask seed from an experiment seed, missingness kind, and rate."""

    kind_key = kind.lower()
    if kind_key not in KIND_OFFSETS:
        raise ValueError(f"unknown missingness kind for seed derivation: {kind}")
    rate_offset = int(round(float(rate) * 10_000))
    return int(base_seed) + KIND_OFFSETS[kind_key] + rate_offset
