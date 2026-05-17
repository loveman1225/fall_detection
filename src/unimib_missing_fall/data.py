"""Data loading utilities for UniMiB-SHAR and synthetic smoke tests."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import numpy as np
from scipy.io import loadmat
from torch.utils.data import Dataset


FALL_CLASS_IDS = set(range(9, 17))


@dataclass(frozen=True)
class TimeSeriesData:
    x: np.ndarray
    y: np.ndarray
    subjects: np.ndarray | None = None
    class_names: tuple[str, ...] | None = None

    def validate(self) -> None:
        if self.x.ndim != 3:
            raise ValueError(f"x must have shape [N, T, C], got {self.x.shape}")
        if self.x.shape[-1] != 3:
            raise ValueError(f"expected 3 accelerometer channels, got {self.x.shape[-1]}")
        if len(self.x) != len(self.y):
            raise ValueError("x and y lengths do not match")
        if self.subjects is not None and len(self.subjects) != len(self.y):
            raise ValueError("subjects and y lengths do not match")


class FallDataset(Dataset):
    def __init__(self, x: np.ndarray, y: np.ndarray) -> None:
        self.x = x.astype(np.float32)
        self.y = y.astype(np.int64)

    def __len__(self) -> int:
        return len(self.y)

    def __getitem__(self, index: int) -> tuple[np.ndarray, np.int64]:
        return self.x[index], self.y[index]


def load_unimib_mat(path: str | Path) -> TimeSeriesData:
    """Load UniMiB-SHAR from MATLAB files or a directory.

    Public copies of UniMiB-SHAR do not always use identical variable names.
    This loader supports common names and fails with an actionable key list.
    """

    path = Path(path)
    if path.is_dir():
        return _load_unimib_directory(path)

    mat = {k: v for k, v in loadmat(path).items() if not k.startswith("__")}
    x = _find_first_array(mat, ("x", "X", "data", "signals", "acc_data", "total_acc"))
    y = _find_first_array(mat, ("y", "Y", "labels", "activity_labels", "activityID", "label"))
    subjects = _find_optional_array(mat, ("subjects", "subject", "subject_id", "subjectID", "sub"))

    if _has_any(mat, ("adl_data", "fall_data")):
        return _load_split_adl_fall(mat)

    x = _reshape_unimib_x(x)
    y = _flatten_labels(y)
    y = _zero_base_labels(y)
    subjects = None if subjects is None else _flatten_labels(subjects)

    data = TimeSeriesData(x=x, y=y, subjects=subjects, class_names=default_class_names())
    data.validate()
    return data


def synthetic_unimib_like(
    n_samples: int = 512,
    sequence_length: int = 151,
    channels: int = 3,
    num_classes: int = 17,
    seed: int = 42,
) -> TimeSeriesData:
    rng = np.random.default_rng(seed)
    y = rng.integers(0, num_classes, size=n_samples)
    t = np.linspace(0, 1, sequence_length, dtype=np.float32)
    x = np.zeros((n_samples, sequence_length, channels), dtype=np.float32)
    for i, label in enumerate(y):
        freq = 1.0 + (label % 6)
        amp = 0.4 + 0.05 * label
        phase = label / num_classes
        base = amp * np.sin(2 * np.pi * (freq * t + phase))
        for c in range(channels):
            x[i, :, c] = base + 0.1 * c * np.cos(2 * np.pi * (freq + c) * t)
        if label in FALL_CLASS_IDS:
            center = rng.integers(sequence_length // 3, 2 * sequence_length // 3)
            x[i, center : center + 5, :] += rng.normal(2.5, 0.4, size=(min(5, sequence_length - center), channels))
    x += rng.normal(0, 0.08, size=x.shape).astype(np.float32)
    subjects = rng.integers(0, 30, size=n_samples)
    data = TimeSeriesData(x=x, y=y.astype(np.int64), subjects=subjects, class_names=default_class_names())
    data.validate()
    return data


def standardize_train_stats(x_train: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mean = x_train.mean(axis=(0, 1), keepdims=True)
    std = x_train.std(axis=(0, 1), keepdims=True)
    std = np.where(std < 1e-6, 1.0, std)
    return mean.astype(np.float32), std.astype(np.float32)


def apply_standardization(x: np.ndarray, mean: np.ndarray, std: np.ndarray) -> np.ndarray:
    return ((x - mean) / std).astype(np.float32)


def default_class_names() -> tuple[str, ...]:
    return (
        "StandingUpFS",
        "StandingUpFL",
        "Walking",
        "Running",
        "GoingUpS",
        "Jumping",
        "GoingDownS",
        "LyingDownFS",
        "SittingDown",
        "FallingForward",
        "FallingRight",
        "FallingBackward",
        "HittingObstacle",
        "FallingWithProtection",
        "FallingBackSittingChair",
        "Syncope",
        "FallingLeft",
    )


def _load_split_adl_fall(mat: Mapping[str, np.ndarray]) -> TimeSeriesData:
    adl_x = _find_first_array(mat, ("adl_data", "ADL_data", "adlData"))
    fall_x = _find_first_array(mat, ("fall_data", "FALL_data", "fallData"))
    adl_y = _find_first_array(mat, ("adl_labels", "ADL_labels", "adl_label", "adlY"))
    fall_y = _find_first_array(mat, ("fall_labels", "FALL_labels", "fall_label", "fallY"))
    x = np.concatenate([_reshape_unimib_x(adl_x), _reshape_unimib_x(fall_x)], axis=0)
    adl_subjects_from_labels = _subjects_from_label_matrix(adl_y)
    fall_subjects_from_labels = _subjects_from_label_matrix(fall_y)
    adl_y = _zero_base_labels(_class_from_label_matrix(adl_y))
    fall_y = _zero_base_labels(_class_from_label_matrix(fall_y))
    if fall_y.min(initial=0) < 9:
        fall_y = fall_y + 9
    y = np.concatenate([adl_y, fall_y], axis=0)
    adl_subjects = _find_optional_array(mat, ("adl_subjects", "adl_subject", "adl_sub"))
    fall_subjects = _find_optional_array(mat, ("fall_subjects", "fall_subject", "fall_sub"))
    subjects = None
    if adl_subjects is not None and fall_subjects is not None:
        subjects = np.concatenate([_flatten_labels(adl_subjects), _flatten_labels(fall_subjects)], axis=0)
    elif adl_subjects_from_labels is not None and fall_subjects_from_labels is not None:
        subjects = np.concatenate([adl_subjects_from_labels, fall_subjects_from_labels], axis=0)
    data = TimeSeriesData(x=x, y=y.astype(np.int64), subjects=subjects, class_names=default_class_names())
    data.validate()
    return data


def _load_unimib_directory(path: Path) -> TimeSeriesData:
    adl_files = sorted(path.glob("*adl*UniMiB*.mat")) + sorted(path.glob("*ADL*UniMiB*.mat"))
    fall_files = sorted(path.glob("*fall*UniMiB*.mat")) + sorted(path.glob("*FALL*UniMiB*.mat"))
    if not adl_files or not fall_files:
        available = ", ".join(p.name for p in path.glob("*.mat"))
        raise FileNotFoundError(f"expected ADL and fall UniMiB .mat files in {path}. Found: {available}")
    adl = {k: v for k, v in loadmat(adl_files[0]).items() if not k.startswith("__")}
    fall = {k: v for k, v in loadmat(fall_files[0]).items() if not k.startswith("__")}
    combined = {
        "adl_data": _find_first_array(adl, ("adl_data", "ADL_data", "data", "X")),
        "fall_data": _find_first_array(fall, ("fall_data", "FALL_data", "data", "X")),
        "adl_labels": _find_first_array(adl, ("adl_labels", "ADL_labels", "labels", "y")),
        "fall_labels": _find_first_array(fall, ("fall_labels", "FALL_labels", "labels", "y")),
    }
    data = _load_split_adl_fall(combined)
    adl_names = _names_from_mat(adl, "adl_names")
    fall_names = _names_from_mat(fall, "fall_names")
    if adl_names and fall_names:
        data = TimeSeriesData(data.x, data.y, data.subjects, tuple(adl_names + fall_names))
        data.validate()
    return data


def _reshape_unimib_x(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x)
    if x.ndim == 3:
        if x.shape[-1] == 3:
            return x.astype(np.float32)
        if x.shape[1] == 3:
            return np.transpose(x, (0, 2, 1)).astype(np.float32)
    if x.ndim == 2:
        if x.shape[1] == 453:
            return x.reshape(x.shape[0], 3, 151).transpose(0, 2, 1).astype(np.float32)
        if x.shape[0] == 453:
            return x.T.reshape(x.shape[1], 3, 151).transpose(0, 2, 1).astype(np.float32)
    raise ValueError(f"cannot reshape UniMiB signal array with shape {x.shape}")


def _flatten_labels(y: np.ndarray) -> np.ndarray:
    return np.asarray(y).reshape(-1).astype(np.int64)


def _class_from_label_matrix(y: np.ndarray) -> np.ndarray:
    y = np.asarray(y)
    if y.ndim == 2 and y.shape[1] >= 1:
        return y[:, 0].astype(np.int64)
    return _flatten_labels(y)


def _subjects_from_label_matrix(y: np.ndarray) -> np.ndarray | None:
    y = np.asarray(y)
    if y.ndim == 2 and y.shape[1] >= 2:
        return y[:, 1].astype(np.int64)
    return None


def _zero_base_labels(y: np.ndarray) -> np.ndarray:
    if len(y) > 0 and y.min() == 1:
        return y - 1
    return y


def _find_first_array(mat: Mapping[str, np.ndarray], candidates: tuple[str, ...]) -> np.ndarray:
    value = _find_optional_array(mat, candidates)
    if value is None:
        available = ", ".join(sorted(mat.keys()))
        raise KeyError(f"none of {candidates} found. Available keys: {available}")
    return value


def _find_optional_array(mat: Mapping[str, np.ndarray], candidates: tuple[str, ...]) -> np.ndarray | None:
    lower = {k.lower(): k for k in mat}
    for candidate in candidates:
        key = lower.get(candidate.lower())
        if key is not None:
            return np.asarray(mat[key])
    return None


def _has_any(mat: Mapping[str, np.ndarray], candidates: tuple[str, ...]) -> bool:
    keys = {k.lower() for k in mat}
    return any(candidate.lower() in keys for candidate in candidates)


def _names_from_mat(mat: Mapping[str, np.ndarray], key: str) -> list[str]:
    if key not in mat:
        return []
    names: list[str] = []
    for item in np.asarray(mat[key]).reshape(-1):
        value = item
        while isinstance(value, np.ndarray) and value.size == 1:
            value = value.item()
        names.append(str(value))
    return names
