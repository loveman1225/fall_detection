"""Generate paper-friendly missingness curves from metrics CSV files."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("metrics_csv", type=Path)
    parser.add_argument("--metric", default="macro_f1")
    parser.add_argument("--output", type=Path, default=Path("runs/figures/missingness_curve.png"))
    args = parser.parse_args()

    grouped: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with open(args.metrics_csv, "r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            label = row.get("kind", "model")
            if "imputation" in row and row["imputation"]:
                label = f"{row.get('imputation')}+{label}"
            grouped[label].append((float(row["rate"]), float(row[args.metric])))

    plt.figure(figsize=(7, 4.5))
    for label, points in sorted(grouped.items()):
        points = sorted(points)
        plt.plot([p[0] for p in points], [p[1] for p in points], marker="o", label=label)
    plt.xlabel("Missing rate")
    plt.ylabel(args.metric)
    plt.grid(True, alpha=0.3)
    plt.legend()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(args.output, dpi=300)
    print(args.output)


if __name__ == "__main__":
    main()
