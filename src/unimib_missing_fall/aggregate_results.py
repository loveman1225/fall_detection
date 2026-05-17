"""Aggregate metric CSV files into mean/std tables."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

from .utils import save_csv, save_json


METRIC_COLUMNS = ("accuracy", "balanced_accuracy", "macro_f1", "weighted_f1", "fall_recall", "fall_precision")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_files", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    grouped: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for path in args.csv_files:
        with open(path, "r", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                key = (row.get("kind", ""), row.get("rate", ""))
                for metric in METRIC_COLUMNS:
                    grouped[key][metric].append(float(row[metric]))

    rows: list[dict[str, str | float]] = []
    for (kind, rate), metrics in sorted(grouped.items(), key=lambda item: (item[0][0], float(item[0][1]))):
        row: dict[str, str | float] = {"kind": kind, "rate": float(rate), "n": len(next(iter(metrics.values())))}
        for metric in METRIC_COLUMNS:
            values = metrics[metric]
            row[f"{metric}_mean"] = mean(values)
            row[f"{metric}_std"] = stdev(values) if len(values) > 1 else 0.0
        rows.append(row)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "missingness_mean_std.csv", rows)
    save_json(args.output_dir / "missingness_mean_std.json", rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
