"""Inspect class and subject coverage for an experiment split."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import numpy as np

from .data import FALL_CLASS_IDS, apply_standardization, load_unimib_mat, standardize_train_stats, synthetic_unimib_like
from .splits import make_split_indices
from .utils import load_config, save_csv, save_json, set_seed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/unimib_tcn.yaml"))
    parser.add_argument("--data", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=Path("runs/split_inspection"))
    args = parser.parse_args()

    config = load_config(args.config)
    seed = int(config.get("seed", 42))
    set_seed(seed)
    if args.synthetic:
        data = synthetic_unimib_like(seed=seed)
    elif args.data:
        data = load_unimib_mat(args.data)
    else:
        raise SystemExit("provide --data path or use --synthetic")

    split_cfg = config.get("split", {})
    train_idx, val_idx, test_idx = make_split_indices(
        data.y,
        data.subjects,
        strategy=split_cfg.get("strategy", "subject_group"),
        test_size=float(split_cfg.get("test_size", 0.2)),
        val_size=float(split_cfg.get("val_size", 0.15)),
        seed=seed,
    )
    num_classes = int(config.get("num_classes", int(data.y.max()) + 1))
    rows = _coverage_rows(data.y, data.subjects, data.class_names, num_classes, train_idx, val_idx, test_idx)
    group_rows = _group_distribution_rows(data.y, train_idx, val_idx, test_idx)
    subject_summary = _subject_summary(data.subjects, train_idx, val_idx, test_idx)
    standardization_summary = _standardization_summary(data.x, train_idx, val_idx, test_idx)
    summary = {
        "seed": seed,
        "strategy": split_cfg.get("strategy", "subject_group"),
        "num_samples": int(len(data.y)),
        "num_subjects": int(len(np.unique(data.subjects))) if data.subjects is not None else None,
        "train_size": int(len(train_idx)),
        "val_size": int(len(val_idx)),
        "test_size": int(len(test_idx)),
        "missing_classes_by_split": _missing_classes(rows),
        "has_subject_leakage": subject_summary["has_subject_leakage"],
        "standardization_fit_split": standardization_summary["fit_split"],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "split_class_coverage.csv", rows)
    save_csv(args.output_dir / "split_group_distribution.csv", group_rows)
    save_json(args.output_dir / "split_summary.json", summary)
    save_json(args.output_dir / "split_subjects.json", subject_summary)
    save_json(args.output_dir / "standardization_summary.json", standardization_summary)
    for row in rows:
        print(row)
    for row in group_rows:
        print(row)
    print(subject_summary)
    print(standardization_summary)
    print(summary)


def _coverage_rows(
    y: np.ndarray,
    subjects: np.ndarray | None,
    class_names: tuple[str, ...] | None,
    num_classes: int,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    test_idx: np.ndarray,
) -> list[dict[str, int | str]]:
    split_indices = {"train": train_idx, "val": val_idx, "test": test_idx}
    rows: list[dict[str, int | str]] = []
    for class_id in range(num_classes):
        row: dict[str, int | str] = {
            "class_id": class_id,
            "class_name": class_names[class_id] if class_names and class_id < len(class_names) else str(class_id),
        }
        for split, indices in split_indices.items():
            class_indices = indices[y[indices] == class_id]
            row[f"{split}_count"] = int(len(class_indices))
            if subjects is not None:
                row[f"{split}_subjects"] = int(len(np.unique(subjects[class_indices]))) if len(class_indices) else 0
        rows.append(row)
    return rows


def _missing_classes(rows: list[dict[str, int | str]]) -> dict[str, list[int]]:
    missing: dict[str, list[int]] = {"train": [], "val": [], "test": []}
    for row in rows:
        class_id = int(row["class_id"])
        for split in missing:
            if int(row[f"{split}_count"]) == 0:
                missing[split].append(class_id)
    return missing


def _group_distribution_rows(
    y: np.ndarray,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    test_idx: np.ndarray,
) -> list[dict[str, int | float | str]]:
    rows: list[dict[str, int | float | str]] = []
    for split, indices in {"train": train_idx, "val": val_idx, "test": test_idx}.items():
        total = len(indices)
        fall_count = int(np.isin(y[indices], list(FALL_CLASS_IDS)).sum())
        adl_count = int(total - fall_count)
        rows.append(
            {
                "split": split,
                "total": int(total),
                "adl_count": adl_count,
                "fall_count": fall_count,
                "adl_fraction": adl_count / max(1, total),
                "fall_fraction": fall_count / max(1, total),
            }
        )
    return rows


def _subject_summary(
    subjects: np.ndarray | None,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    test_idx: np.ndarray,
) -> dict[str, Any]:
    if subjects is None:
        return {
            "has_subjects": False,
            "has_subject_leakage": None,
            "train_subjects": [],
            "val_subjects": [],
            "test_subjects": [],
            "overlaps": {},
        }

    split_subjects = {
        "train": _sorted_ints(np.unique(subjects[train_idx])),
        "val": _sorted_ints(np.unique(subjects[val_idx])),
        "test": _sorted_ints(np.unique(subjects[test_idx])),
    }
    overlaps = {
        "train_val": _intersection(split_subjects["train"], split_subjects["val"]),
        "train_test": _intersection(split_subjects["train"], split_subjects["test"]),
        "val_test": _intersection(split_subjects["val"], split_subjects["test"]),
    }
    return {
        "has_subjects": True,
        "has_subject_leakage": any(len(values) > 0 for values in overlaps.values()),
        "train_subject_count": len(split_subjects["train"]),
        "val_subject_count": len(split_subjects["val"]),
        "test_subject_count": len(split_subjects["test"]),
        "train_subjects": split_subjects["train"],
        "val_subjects": split_subjects["val"],
        "test_subjects": split_subjects["test"],
        "overlaps": overlaps,
    }


def _standardization_summary(
    x: np.ndarray,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    test_idx: np.ndarray,
) -> dict[str, Any]:
    mean, std = standardize_train_stats(x[train_idx])
    x_std = apply_standardization(x, mean, std)
    split_indices = {"train": train_idx, "val": val_idx, "test": test_idx}
    split_stats = {}
    for split, indices in split_indices.items():
        split_x = x_std[indices]
        split_stats[split] = {
            "mean": _float_list(split_x.mean(axis=(0, 1))),
            "std": _float_list(split_x.std(axis=(0, 1))),
        }
    train_mean_abs_max = float(np.max(np.abs(split_stats["train"]["mean"])))
    train_std_abs_error_max = float(np.max(np.abs(np.asarray(split_stats["train"]["std"]) - 1.0)))
    return {
        "fit_split": "train",
        "channel_mean": _float_list(mean.reshape(-1)),
        "channel_std": _float_list(std.reshape(-1)),
        "train_standardized_mean_abs_max": train_mean_abs_max,
        "train_standardized_std_abs_error_max": train_std_abs_error_max,
        "split_stats_after_train_standardization": split_stats,
    }


def _sorted_ints(values: np.ndarray) -> list[int]:
    return [int(value) for value in sorted(values.tolist())]


def _intersection(left: list[int], right: list[int]) -> list[int]:
    return sorted(set(left).intersection(right))


def _float_list(values: np.ndarray) -> list[float]:
    return [float(value) for value in np.asarray(values).reshape(-1)]


if __name__ == "__main__":
    main()
