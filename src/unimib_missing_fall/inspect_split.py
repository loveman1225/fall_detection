"""Inspect class and subject coverage for an experiment split."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from .data import load_unimib_mat, synthetic_unimib_like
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
    summary = {
        "seed": seed,
        "strategy": split_cfg.get("strategy", "subject_group"),
        "num_samples": int(len(data.y)),
        "num_subjects": int(len(np.unique(data.subjects))) if data.subjects is not None else None,
        "train_size": int(len(train_idx)),
        "val_size": int(len(val_idx)),
        "test_size": int(len(test_idx)),
        "missing_classes_by_split": _missing_classes(rows),
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "split_class_coverage.csv", rows)
    save_json(args.output_dir / "split_summary.json", summary)
    for row in rows:
        print(row)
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


if __name__ == "__main__":
    main()
