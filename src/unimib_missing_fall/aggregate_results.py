"""Aggregate metric CSV files into mean/std tables."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev
from typing import Any

from .utils import save_csv, save_json


METRIC_COLUMNS = ("accuracy", "balanced_accuracy", "macro_f1", "weighted_f1", "fall_recall", "fall_precision")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_files", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    rows = aggregate_results(args.csv_files)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "missingness_mean_std.csv", rows)
    save_json(args.output_dir / "missingness_mean_std.json", rows)
    for row in rows:
        print(row)


def aggregate_results(csv_files: list[Path]) -> list[dict[str, Any]]:
    rows_by_source: list[tuple[str, list[dict[str, str]]]] = []
    for path in csv_files:
        with open(path, "r", encoding="utf-8") as handle:
            rows_by_source.append((str(path), list(csv.DictReader(handle))))
    return aggregate_result_rows(rows_by_source)


def aggregate_result_rows(rows_by_source: list[tuple[str, list[dict[str, str]]]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    sources: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    for source, rows in rows_by_source:
        for row in rows:
            key = _row_key(row, source)
            sources[key].add(source)
            for metric in METRIC_COLUMNS:
                grouped[key][metric].append(float(row[metric]))

    summary_rows: list[dict[str, Any]] = []
    for kind, rate, protocol in sorted(grouped, key=lambda key: (key[2], key[0], float(key[1]))):
        metrics = grouped[(kind, rate, protocol)]
        row: dict[str, Any] = {
            "kind": kind,
            "rate": float(rate),
            "protocol": protocol,
            "n": len(next(iter(metrics.values()))),
            "source_count": len(sources[(kind, rate, protocol)]),
        }
        for metric in METRIC_COLUMNS:
            values = metrics[metric]
            row[f"{metric}_mean"] = mean(values)
            row[f"{metric}_std"] = stdev(values) if len(values) > 1 else 0.0
        summary_rows.append(row)
    return summary_rows


def _row_key(row: dict[str, str], source: str) -> tuple[str, str, str]:
    try:
        kind = row["kind"]
        rate = row["rate"]
    except KeyError as exc:
        raise ValueError(f"{source} is missing required column: {exc.args[0]}") from exc
    return kind, rate, row.get("protocol") or "legacy"


if __name__ == "__main__":
    main()
