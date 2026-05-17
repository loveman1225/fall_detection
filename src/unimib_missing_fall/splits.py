"""Train/validation/test splitting utilities."""

from __future__ import annotations

import numpy as np
from sklearn.model_selection import GroupShuffleSplit, StratifiedShuffleSplit


def make_split_indices(
    y: np.ndarray,
    subjects: np.ndarray | None = None,
    strategy: str = "subject_group",
    test_size: float = 0.2,
    val_size: float = 0.15,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    indices = np.arange(len(y))
    if strategy == "subject_group" and subjects is not None and len(np.unique(subjects)) >= 3:
        outer = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        train_val_idx, test_idx = next(outer.split(indices, y, groups=subjects))
        inner_val_size = val_size / max(1e-8, 1.0 - test_size)
        inner = GroupShuffleSplit(n_splits=1, test_size=inner_val_size, random_state=seed + 1)
        train_rel, val_rel = next(inner.split(train_val_idx, y[train_val_idx], groups=subjects[train_val_idx]))
        return train_val_idx[train_rel], train_val_idx[val_rel], test_idx

    outer = StratifiedShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train_val_idx, test_idx = next(outer.split(indices, y))
    inner_val_size = val_size / max(1e-8, 1.0 - test_size)
    inner = StratifiedShuffleSplit(n_splits=1, test_size=inner_val_size, random_state=seed + 1)
    train_rel, val_rel = next(inner.split(train_val_idx, y[train_val_idx]))
    return train_val_idx[train_rel], train_val_idx[val_rel], test_idx
