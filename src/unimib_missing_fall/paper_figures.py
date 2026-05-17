"""Generate paper figures from existing experiment summaries."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .utils import save_json


CURVE_MODELS = (
    ("v1_masked_tcn", "v1 masked TCN", "unimib_real_tcn_3seed_summary", "#4c78a8", "o"),
    (
        "v1_no_reconstruction",
        "no-reconstruction",
        "unimib_real_tcn_no_reconstruction_3seed_summary",
        "#f58518",
        "s",
    ),
    ("v2_confidence_full", "v2 confidence full", "unimib_real_confidence_tcn_3seed_summary", "#54a24b", "^"),
)
CURVE_KINDS = ("block", "mixed")
TRADEOFF_CLASSES = (
    "walking",
    "running",
    "jumping",
    "going_down",
    "falling_obstacle",
    "falling_syncope",
    "falling_left",
)
HIGHLIGHT_CLASSES = {"falling_obstacle", "falling_syncope", "falling_left"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"))
    parser.add_argument("--output-dir", type=Path, default=Path("runs/paper_figures"))
    parser.add_argument("--synthetic", action="store_true", help="Use built-in synthetic summaries for smoke testing.")
    args = parser.parse_args()

    if args.synthetic:
        curve_data, class_data = synthetic_figure_data()
    else:
        curve_data = load_curve_data(args.runs_dir)
        class_data = load_class_tradeoff_data(args.runs_dir)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "macro_f1_missingness_curve": plot_missingness_curve(curve_data, args.output_dir),
        "class_tradeoff_bar": plot_class_tradeoff_bar(class_data, args.output_dir),
    }
    save_json(args.output_dir / "manifest.json", files)
    for name, outputs in files.items():
        print(f"{name}: {', '.join(outputs)}")


def synthetic_figure_data() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    curve_rows: list[dict[str, Any]] = []
    for model_id, label, _, _, _ in CURVE_MODELS:
        base = 0.62 if model_id == "v1_no_reconstruction" else 0.58
        for kind in CURVE_KINDS:
            for step, rate in enumerate((0.1, 0.2, 0.3, 0.4, 0.5, 0.6)):
                curve_rows.append(
                    {
                        "model_id": model_id,
                        "model": label,
                        "kind": kind,
                        "rate": rate,
                        "macro_f1_mean": base - step * (0.03 if kind == "block" else 0.015),
                        "macro_f1_std": 0.01,
                    }
                )
    class_rows = [
        _class_row("walking", "adl", 0.90, 0.03),
        _class_row("running", "adl", 0.95, 0.01),
        _class_row("jumping", "adl", 0.88, 0.06),
        _class_row("going_down", "adl", 0.85, 0.05),
        _class_row("falling_obstacle", "fall", 0.55, 0.06),
        _class_row("falling_syncope", "fall", 0.25, 0.04),
        _class_row("falling_left", "fall", 0.30, 0.05),
    ]
    return curve_rows, class_rows


def load_curve_data(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model_id, label, summary_dir, _, _ in CURVE_MODELS:
        path = runs_dir / summary_dir / "missingness_mean_std.csv"
        for row in _load_csv(path):
            if row["kind"] not in CURVE_KINDS:
                continue
            rows.append(
                {
                    "model_id": model_id,
                    "model": label,
                    "kind": row["kind"],
                    "rate": float(row["rate"]),
                    "macro_f1_mean": float(row["macro_f1_mean"]),
                    "macro_f1_std": float(row["macro_f1_std"]),
                }
            )
    return rows


def load_class_tradeoff_data(runs_dir: Path) -> list[dict[str, Any]]:
    rows = _load_csv(runs_dir / "analysis_no_recon_mixed06_3seed_summary" / "per_class_mean_std.csv")
    by_name = {row["class_name"]: row for row in rows}
    return [
        _class_row(
            name,
            by_name[name]["group"],
            float(by_name[name]["f1_mean"]),
            float(by_name[name]["f1_std"]),
        )
        for name in TRADEOFF_CLASSES
    ]


def plot_missingness_curve(rows: list[dict[str, Any]], output_dir: Path) -> list[str]:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for axis, kind in zip(axes, CURVE_KINDS):
        kind_rows = [row for row in rows if row["kind"] == kind]
        for model_id, label, _, color, marker in CURVE_MODELS:
            model_rows = sorted([row for row in kind_rows if row["model_id"] == model_id], key=lambda row: row["rate"])
            rates = [row["rate"] for row in model_rows]
            means = [row["macro_f1_mean"] for row in model_rows]
            stds = [row["macro_f1_std"] for row in model_rows]
            lower = [mean - std for mean, std in zip(means, stds)]
            upper = [mean + std for mean, std in zip(means, stds)]
            axis.plot(rates, means, marker=marker, color=color, linewidth=2, label=label)
            axis.fill_between(rates, lower, upper, color=color, alpha=0.14, linewidth=0)
        axis.set_title(f"{kind} missingness")
        axis.set_xlabel("Missing rate")
        axis.set_xticks([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
        axis.grid(True, axis="y", alpha=0.3)
    axes[0].set_ylabel("Macro-F1")
    axes[1].legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    return _save_figure(fig, output_dir, "macro_f1_missingness_curve")


def plot_class_tradeoff_bar(rows: list[dict[str, Any]], output_dir: Path) -> list[str]:
    labels = [row["class_name"].replace("_", "\n") for row in rows]
    means = [row["f1_mean"] for row in rows]
    stds = [row["f1_std"] for row in rows]
    colors = ["#e45756" if row["class_name"] in HIGHLIGHT_CLASSES else "#4c78a8" for row in rows]

    fig, axis = plt.subplots(figsize=(10, 4.5))
    axis.bar(labels, means, yerr=stds, color=colors, capsize=4)
    axis.set_ylabel("F1 at mixed 0.6")
    axis.set_ylim(0.0, 1.05)
    axis.grid(True, axis="y", alpha=0.3)
    axis.set_title("Key per-class trade-offs under mixed 0.6 missingness")
    fig.tight_layout()
    return _save_figure(fig, output_dir, "class_tradeoff_bar")


def _save_figure(fig: plt.Figure, output_dir: Path, stem: str) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = [output_dir / f"{stem}.png", output_dir / f"{stem}.pdf"]
    for path in paths:
        fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return [str(path) for path in paths]


def _class_row(class_name: str, group: str, f1_mean: float, f1_std: float) -> dict[str, Any]:
    return {"class_name": class_name, "group": group, "f1_mean": f1_mean, "f1_std": f1_std}


def _load_csv(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


if __name__ == "__main__":
    main()
