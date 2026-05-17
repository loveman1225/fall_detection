"""Aggregate per-class metric CSV files into mean/std tables."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev
from typing import Any

from .utils import save_csv, save_json


METRIC_COLUMNS = ("precision", "recall", "f1")
GROUP_COLUMNS = ("class_id", "class_name", "group")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_files", nargs="*", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--synthetic", action="store_true", help="Run with built-in synthetic per-class rows.")
    args = parser.parse_args()

    if args.synthetic:
        rows = aggregate_per_class_rows(_synthetic_rows())
    else:
        if not args.csv_files:
            raise SystemExit("provide per_class_metrics.csv files or use --synthetic")
        rows = aggregate_per_class(args.csv_files)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "per_class_mean_std.csv", rows)
    save_json(args.output_dir / "per_class_mean_std.json", rows)
    for row in rows:
        print(row)


def aggregate_per_class(csv_files: list[Path]) -> list[dict[str, Any]]:
    rows_by_source: list[tuple[str, list[dict[str, str]]]] = []

    for path in csv_files:
        with open(path, "r", encoding="utf-8") as handle:
            rows_by_source.append((str(path), list(csv.DictReader(handle))))

    return aggregate_per_class_rows(rows_by_source)


def aggregate_per_class_rows(rows_by_source: list[tuple[str, list[dict[str, str]]]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[int, str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    supports: dict[tuple[int, str, str], list[int]] = defaultdict(list)

    for source, rows in rows_by_source:
        for row in rows:
            key = _row_key(row, source)
            for metric in METRIC_COLUMNS:
                grouped[key][metric].append(float(row[metric]))
            supports[key].append(int(row["support"]))

    return [_summary_row(key, grouped[key], supports[key]) for key in sorted(grouped)]


def _row_key(row: dict[str, str], source: str) -> tuple[int, str, str]:
    try:
        return int(row["class_id"]), row["class_name"], row["group"]
    except KeyError as exc:
        raise ValueError(f"{source} is missing required column: {exc.args[0]}") from exc


def _summary_row(
    key: tuple[int, str, str],
    metrics: dict[str, list[float]],
    support_values: list[int],
) -> dict[str, Any]:
    class_id, class_name, group = key
    row: dict[str, Any] = {
        "class_id": class_id,
        "class_name": class_name,
        "group": group,
        "n": len(support_values),
        "support_mean": mean(support_values),
        "support_std": stdev(support_values) if len(support_values) > 1 else 0.0,
    }
    for metric in METRIC_COLUMNS:
        values = metrics[metric]
        row[f"{metric}_mean"] = mean(values)
        row[f"{metric}_std"] = stdev(values) if len(values) > 1 else 0.0
    return row


def _synthetic_rows() -> list[tuple[str, list[dict[str, str]]]]:
    return [
        (
            "synthetic_seed1",
            [
                _synthetic_row(0, "standing_up", "adl", 0.50, 0.60, 0.55, 10),
                _synthetic_row(9, "falling_forward", "fall", 0.70, 0.80, 0.75, 5),
            ],
        ),
        (
            "synthetic_seed2",
            [
                _synthetic_row(0, "standing_up", "adl", 0.70, 0.80, 0.75, 14),
                _synthetic_row(9, "falling_forward", "fall", 0.90, 1.00, 0.95, 7),
            ],
        ),
    ]


def _synthetic_row(
    class_id: int,
    class_name: str,
    group: str,
    precision: float,
    recall: float,
    f1: float,
    support: int,
) -> dict[str, str]:
    return {
        "class_id": str(class_id),
        "class_name": class_name,
        "group": group,
        "precision": str(precision),
        "recall": str(recall),
        "f1": str(f1),
        "support": str(support),
    }


if __name__ == "__main__":
    main()
