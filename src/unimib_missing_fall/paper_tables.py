"""Build paper-ready tables from existing experiment outputs."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev
from typing import Any

from .utils import save_csv, save_json


METRIC_COLUMNS = ("accuracy", "balanced_accuracy", "macro_f1", "weighted_f1", "fall_recall", "fall_precision")
SEEDS = (35, 42, 118)
MODEL_SPECS = (
    ("v1_masked_tcn", "v1 masked TCN", "unimib_real_tcn_seed{seed}", "unimib_real_tcn_3seed_summary"),
    ("v1_no_mask", "v1 no-mask", "unimib_real_tcn_no_mask_seed{seed}", "unimib_real_tcn_no_mask_3seed_summary"),
    (
        "v1_no_reconstruction",
        "v1 no-reconstruction",
        "unimib_real_tcn_no_reconstruction_seed{seed}",
        "unimib_real_tcn_no_reconstruction_3seed_summary",
    ),
    (
        "v2_confidence_full",
        "v2 confidence full",
        "unimib_real_confidence_tcn_seed{seed}",
        "unimib_real_confidence_tcn_3seed_summary",
    ),
    (
        "v2_no_summary",
        "v2 no-summary",
        "unimib_real_confidence_tcn_no_summary_seed{seed}",
        "unimib_real_confidence_tcn_no_summary_3seed_summary",
    ),
    (
        "v2_no_confidence_loss",
        "v2 no-confidence-loss",
        "unimib_real_confidence_tcn_no_confidence_loss_seed{seed}",
        "unimib_real_confidence_tcn_no_confidence_loss_3seed_summary",
    ),
)
BASELINE_SPECS = (
    ("logreg", "logreg", "unimib_real_baseline_logreg_full"),
    ("rf_linear", "RF + linear", "unimib_real_baseline_rf_full"),
)
CALIBRATED_MODEL_SPECS = (
    (
        "calibrated_no_reconstruction",
        "no-reconstruction calibrated",
        "unimib_real_tcn_no_reconstruction_calibrated_seed{seed}",
        "unimib_real_tcn_no_reconstruction_calibrated_3seed_summary",
    ),
    (
        "calibrated_v1_masked_tcn",
        "v1 masked TCN calibrated",
        "unimib_real_tcn_calibrated_seed{seed}",
        "unimib_real_tcn_calibrated_3seed_summary",
    ),
    (
        "calibrated_no_mask",
        "no-mask calibrated",
        "unimib_real_tcn_no_mask_calibrated_seed{seed}",
        "unimib_real_tcn_no_mask_calibrated_3seed_summary",
    ),
)
CALIBRATED_BASELINE_SPECS = (
    ("calibrated_logreg", "logreg calibrated", "unimib_real_baseline_logreg_calibrated_full"),
    ("calibrated_rf_linear", "RF + linear calibrated", "unimib_real_baseline_rf_calibrated_full"),
)
TRADEOFF_CLASSES = (
    "walking",
    "running",
    "going_up",
    "jumping",
    "going_down",
    "falling_obstacle",
    "falling_syncope",
    "falling_left",
    "falling_protection",
    "falling_right",
)
CALIBRATED_TRADEOFF_CLASSES = (
    "walking",
    "running",
    "jumping",
    "falling_obstacle",
    "falling_syncope",
    "falling_left",
)
LATEX_TABLE_SPECS = {
    "complete_test_main": {
        "caption": "Clean-test TCN performance and single-split baseline reference results.",
        "label": "tab:complete-test-main",
        "columns": [
            ("model", "Model"),
            ("accuracy", "Accuracy"),
            ("balanced_accuracy", "Balanced Acc."),
            ("macro_f1", "Macro-F1"),
            ("weighted_f1", "Weighted-F1"),
            ("fall_recall", "Fall Recall"),
        ],
    },
    "high_missing_robustness": {
        "caption": "Robustness under 60\\% block and mixed missingness.",
        "label": "tab:high-missing-robustness",
        "columns": [
            ("model", "Model"),
            ("block_0.6_macro_f1", "Block 0.6 Macro-F1"),
            ("mixed_0.6_macro_f1", "Mixed 0.6 Macro-F1"),
            ("block_0.6_fall_recall", "Block 0.6 Fall Recall"),
            ("mixed_0.6_fall_recall", "Mixed 0.6 Fall Recall"),
        ],
    },
    "baseline_comparison": {
        "caption": "Classical imputation-plus-classifier baselines and the TCN reference row.",
        "label": "tab:baseline-comparison",
        "columns": [
            ("baseline", "Method"),
            ("best_setting", "Best Setting"),
            ("best_macro_f1", "Best Macro-F1"),
            ("block_0.6_linear_macro_f1", "Block 0.6 Macro-F1"),
            ("mixed_0.6_linear_macro_f1", "Mixed 0.6 Macro-F1"),
        ],
    },
    "class_tradeoff": {
        "caption": "Selected per-class trade-offs for the no-reconstruction model.",
        "label": "tab:class-tradeoff",
        "columns": [
            ("class_name", "Class"),
            ("group", "Group"),
            ("mixed_0.3_f1", "Mixed 0.3 F1"),
            ("mixed_0.6_f1", "Mixed 0.6 F1"),
            ("mixed_0.6_recall", "Mixed 0.6 Recall"),
        ],
    },
    "calibrated_tcn_clean_test": {
        "caption": "Clean-test performance under the calibrated missingness protocol training configuration.",
        "label": "tab:calibrated-clean-test",
        "columns": [
            ("model", "Model"),
            ("accuracy", "Accuracy"),
            ("balanced_accuracy", "Balanced Acc."),
            ("macro_f1", "Macro-F1"),
            ("weighted_f1", "Weighted-F1"),
            ("fall_recall", "Fall Recall"),
        ],
    },
    "calibrated_high_missing_robustness": {
        "caption": "Robustness under calibrated 60\\% block, mixed, and point missingness.",
        "label": "tab:calibrated-high-missing",
        "columns": [
            ("model", "Model"),
            ("mixed_0.6_macro_f1", "Mixed 0.6 Macro-F1"),
            ("block_0.6_macro_f1", "Block 0.6 Macro-F1"),
            ("point_0.6_macro_f1", "Point 0.6 Macro-F1"),
            ("mixed_0.6_fall_recall", "Mixed 0.6 Fall Recall"),
        ],
    },
    "calibrated_baseline_comparison": {
        "caption": "Calibrated classical baseline single-split reference results.",
        "label": "tab:calibrated-baseline",
        "columns": [
            ("baseline", "Method"),
            ("best_setting", "Best Setting"),
            ("best_macro_f1", "Best Macro-F1"),
            ("mixed_0.6_linear_macro_f1", "Mixed 0.6 Macro-F1"),
            ("block_0.6_linear_macro_f1", "Block 0.6 Macro-F1"),
            ("point_0.6_linear_macro_f1", "Point 0.6 Macro-F1"),
        ],
    },
    "calibrated_class_tradeoff": {
        "caption": "Compact calibrated per-class sensitivity check for selected stable and difficult classes.",
        "label": "tab:calibrated-class-tradeoff",
        "columns": [
            ("class_name", "Class"),
            ("group", "Group"),
            ("mixed_0.3_f1", "Mixed 0.3 F1"),
            ("mixed_0.6_f1", "Mixed 0.6 F1"),
            ("mixed_0.6_recall", "Mixed 0.6 Recall"),
        ],
    },
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"))
    parser.add_argument("--output-dir", type=Path, default=Path("runs/paper_tables"))
    parser.add_argument("--synthetic", action="store_true", help="Use built-in synthetic rows for smoke testing.")
    args = parser.parse_args()

    if args.synthetic:
        tables = build_synthetic_tables()
    else:
        tables = build_paper_tables(args.runs_dir)

    write_tables(args.output_dir, tables)
    if not args.synthetic:
        save_json(args.output_dir / "source_trace.json", build_source_trace(args.runs_dir))
    for name, rows in tables.items():
        print(f"{name}: {len(rows)} rows")


def build_paper_tables(runs_dir: Path) -> dict[str, list[dict[str, Any]]]:
    return {
        "complete_test_main": build_complete_test_main(runs_dir),
        "high_missing_robustness": build_high_missing_robustness(runs_dir),
        "baseline_comparison": build_baseline_comparison(runs_dir),
        "class_tradeoff": build_class_tradeoff(runs_dir),
        "calibrated_tcn_clean_test": build_calibrated_tcn_clean_test(runs_dir),
        "calibrated_high_missing_robustness": build_calibrated_high_missing_robustness(runs_dir),
        "calibrated_baseline_comparison": build_calibrated_baseline_comparison(runs_dir),
        "calibrated_class_tradeoff": build_calibrated_class_tradeoff(runs_dir),
    }


def build_source_trace(runs_dir: Path) -> dict[str, Any]:
    return {
        "complete_test_main": {
            "tcn_clean_test_metrics": [
                {
                    "model_id": model_id,
                    "seed": seed,
                    "path": str(runs_dir / seed_pattern.format(seed=seed) / "test_metrics.json"),
                }
                for model_id, _, seed_pattern, _ in MODEL_SPECS
                for seed in SEEDS
            ],
            "baseline_metrics": [
                {
                    "baseline_id": baseline_id,
                    "path": str(runs_dir / baseline_dir / "baseline_metrics.csv"),
                    "note": "single split baseline reference, not 3-seed clean-test TCN",
                }
                for baseline_id, _, baseline_dir in BASELINE_SPECS
            ],
        },
        "high_missing_robustness": {
            "summary_metrics": [
                {
                    "model_id": model_id,
                    "path": str(runs_dir / summary_dir / "missingness_mean_std.csv"),
                }
                for model_id, _, _, summary_dir in MODEL_SPECS
            ]
        },
        "baseline_comparison": {
            "baseline_metrics": [
                {
                    "baseline_id": baseline_id,
                    "path": str(runs_dir / baseline_dir / "baseline_metrics.csv"),
                    "note": "single split baseline reference",
                }
                for baseline_id, _, baseline_dir in BASELINE_SPECS
            ],
            "tcn_reference": {
                "clean_test_metrics": [
                    str(runs_dir / "unimib_real_tcn_no_reconstruction_seed{seed}".format(seed=seed) / "test_metrics.json")
                    for seed in SEEDS
                ],
                "missingness_summary": str(
                    runs_dir / "unimib_real_tcn_no_reconstruction_3seed_summary" / "missingness_mean_std.csv"
                ),
            },
        },
        "class_tradeoff": {
            "per_class_summaries": [
                str(runs_dir / "analysis_no_recon_mixed03_3seed_summary" / "per_class_mean_std.csv"),
                str(runs_dir / "analysis_no_recon_mixed06_3seed_summary" / "per_class_mean_std.csv"),
            ]
        },
        "calibrated_tcn_clean_test": {
            "tcn_clean_test_metrics": [
                {
                    "model_id": model_id,
                    "seed": seed,
                    "path": str(runs_dir / seed_pattern.format(seed=seed) / "test_metrics.json"),
                    "protocol": "calibrated",
                }
                for model_id, _, seed_pattern, _ in CALIBRATED_MODEL_SPECS
                for seed in SEEDS
            ]
        },
        "calibrated_high_missing_robustness": {
            "summary_metrics": [
                {
                    "model_id": model_id,
                    "path": str(runs_dir / summary_dir / "missingness_mean_std.csv"),
                    "protocol": "calibrated",
                }
                for model_id, _, _, summary_dir in CALIBRATED_MODEL_SPECS
            ]
        },
        "calibrated_baseline_comparison": {
            "baseline_metrics": [
                {
                    "baseline_id": baseline_id,
                    "path": str(runs_dir / baseline_dir / "baseline_metrics.csv"),
                    "protocol": "calibrated",
                    "note": "single split baseline reference, not 3-seed TCN",
                }
                for baseline_id, _, baseline_dir in CALIBRATED_BASELINE_SPECS
            ]
        },
        "calibrated_class_tradeoff": {
            "per_class_summaries": [
                str(runs_dir / "analysis_no_recon_calibrated_mixed03_3seed_summary" / "per_class_mean_std.csv"),
                str(runs_dir / "analysis_no_recon_calibrated_mixed06_3seed_summary" / "per_class_mean_std.csv"),
            ],
            "protocol": "calibrated",
            "note": "compact selected-class sensitivity check, not a replacement for the main aggregate tables",
        },
    }


def build_synthetic_tables() -> dict[str, list[dict[str, Any]]]:
    rows = [
        {
            "model_id": "v1_masked_tcn",
            "model": "v1 masked TCN",
            "evaluation": "clean test",
            "accuracy": _fmt_pm(0.70, 0.01),
            "balanced_accuracy": _fmt_pm(0.60, 0.01),
            "macro_f1": _fmt_pm(0.61, 0.02),
            "weighted_f1": _fmt_pm(0.70, 0.01),
            "fall_recall": _fmt_pm(0.96, 0.01),
            "fall_precision": _fmt_pm(0.95, 0.01),
            "note": "",
        },
        {
            "model_id": "v1_no_reconstruction",
            "model": "v1 no-reconstruction",
            "evaluation": "clean test",
            "accuracy": _fmt_pm(0.74, 0.01),
            "balanced_accuracy": _fmt_pm(0.63, 0.01),
            "macro_f1": _fmt_pm(0.63, 0.01),
            "weighted_f1": _fmt_pm(0.74, 0.01),
            "fall_recall": _fmt_pm(0.98, 0.01),
            "fall_precision": _fmt_pm(0.97, 0.01),
            "note": "",
        },
    ]
    return {
        "complete_test_main": rows,
        "high_missing_robustness": [
            {
                "model_id": "v1_no_reconstruction",
                "model": "v1 no-reconstruction",
                "block_0.6_macro_f1": _fmt_pm(0.44, 0.04),
                "mixed_0.6_macro_f1": _fmt_pm(0.57, 0.03),
            }
        ],
        "baseline_comparison": [
            {
                "baseline": "RF + linear",
                "best_setting": "point 0.2 linear",
                "best_macro_f1": "0.5041",
                "point_0.6_linear_macro_f1": "0.4927",
                "mixed_0.6_linear_macro_f1": "0.4500",
                "note": "Synthetic smoke row.",
            }
        ],
        "class_tradeoff": [
            {
                "class_name": "falling_left",
                "group": "fall",
                "mixed_0.3_f1": _fmt_pm(0.40, 0.03),
                "mixed_0.6_f1": _fmt_pm(0.30, 0.05),
                "paper_role": "高缺失下较弱类别",
            }
        ],
        "calibrated_tcn_clean_test": [
            {
                "model_id": "calibrated_no_reconstruction",
                "model": "no-reconstruction calibrated",
                "evaluation": "clean test",
                "accuracy": _fmt_pm(0.72, 0.02),
                "balanced_accuracy": _fmt_pm(0.60, 0.02),
                "macro_f1": _fmt_pm(0.60, 0.02),
                "weighted_f1": _fmt_pm(0.72, 0.02),
                "fall_recall": _fmt_pm(0.98, 0.01),
                "fall_precision": _fmt_pm(0.97, 0.01),
                "note": "Synthetic calibrated smoke row.",
            }
        ],
        "calibrated_high_missing_robustness": [
            {
                "model_id": "calibrated_no_reconstruction",
                "model": "no-reconstruction calibrated",
                "mixed_0.6_macro_f1": _fmt_pm(0.49, 0.03),
                "block_0.6_macro_f1": _fmt_pm(0.42, 0.03),
                "point_0.6_macro_f1": _fmt_pm(0.49, 0.04),
                "mixed_0.6_fall_recall": _fmt_pm(0.93, 0.02),
            }
        ],
        "calibrated_baseline_comparison": [
            {
                "baseline": "RF + linear calibrated",
                "best_setting": "point 0.4 linear",
                "best_macro_f1": "0.5081",
                "mixed_0.6_linear_macro_f1": "0.3888",
                "block_0.6_linear_macro_f1": "0.3286",
                "point_0.6_linear_macro_f1": "0.4928",
                "note": "Synthetic calibrated baseline smoke row.",
            }
        ],
        "calibrated_class_tradeoff": [
            {
                "class_name": "falling_left",
                "group": "fall",
                "mixed_0.3_f1": _fmt_pm(0.37, 0.03),
                "mixed_0.6_f1": _fmt_pm(0.23, 0.05),
                "mixed_0.6_recall": _fmt_pm(0.25, 0.11),
                "paper_role": "Compact calibrated sensitivity row.",
            }
        ],
    }


def build_complete_test_main(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model_id, model_name, seed_pattern, _ in MODEL_SPECS:
        summaries = [_load_json(runs_dir / seed_pattern.format(seed=seed) / "test_metrics.json") for seed in SEEDS]
        row: dict[str, Any] = {
            "model_id": model_id,
            "model": model_name,
            "evaluation": "clean test",
        }
        for metric in METRIC_COLUMNS:
            values = [float(summary[metric]) for summary in summaries]
            row[metric] = _fmt_pm(mean(values), _std(values))
        row["note"] = "3 seeds: 35/42/118"
        rows.append(row)

    for baseline_id, baseline_name, baseline_dir in BASELINE_SPECS:
        best = _best_baseline_row(runs_dir / baseline_dir / "baseline_metrics.csv")
        rows.append(
            {
                "model_id": baseline_id,
                "model": baseline_name,
                "evaluation": "best missingness setting",
                "accuracy": _fmt_float(best["accuracy"]),
                "balanced_accuracy": _fmt_float(best["balanced_accuracy"]),
                "macro_f1": _fmt_float(best["macro_f1"]),
                "weighted_f1": _fmt_float(best["weighted_f1"]),
                "fall_recall": _fmt_float(best["fall_recall"]),
                "fall_precision": _fmt_float(best["fall_precision"]),
                "note": f"{best['kind']} {best['rate']} with {best['imputation']} imputation; not clean-test comparable.",
            }
        )
    return rows


def build_high_missing_robustness(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model_id, model_name, _, summary_dir in MODEL_SPECS:
        summary_rows = _load_csv(runs_dir / summary_dir / "missingness_mean_std.csv")
        row = {
            "model_id": model_id,
            "model": model_name,
            "block_0.6_macro_f1": _missing_metric(summary_rows, "block", "0.6", "macro_f1"),
            "mixed_0.6_macro_f1": _missing_metric(summary_rows, "mixed", "0.6", "macro_f1"),
            "block_0.6_fall_recall": _missing_metric(summary_rows, "block", "0.6", "fall_recall"),
            "mixed_0.6_fall_recall": _missing_metric(summary_rows, "mixed", "0.6", "fall_recall"),
        }
        rows.append(row)
    return rows


def build_baseline_comparison(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for _, baseline_name, baseline_dir in BASELINE_SPECS:
        baseline_rows = _load_csv(runs_dir / baseline_dir / "baseline_metrics.csv")
        best = max(baseline_rows, key=lambda row: float(row["macro_f1"]))
        rows.append(
            {
                "baseline": baseline_name,
                "best_setting": f"{best['kind']} {best['rate']} {best['imputation']}",
                "best_macro_f1": _fmt_float(best["macro_f1"]),
                "point_0.6_linear_macro_f1": _baseline_metric(baseline_rows, "point", "0.6", "linear", "macro_f1"),
                "block_0.6_linear_macro_f1": _baseline_metric(baseline_rows, "block", "0.6", "linear", "macro_f1"),
                "mixed_0.6_linear_macro_f1": _baseline_metric(baseline_rows, "mixed", "0.6", "linear", "macro_f1"),
                "note": "Baseline rows are single split evaluations, not 3-seed mean/std.",
            }
        )
    rows.append(
        {
            "baseline": "Mask-aware TCN no-reconstruction",
            "best_setting": "clean test, 3 seeds",
            "best_macro_f1": _complete_metric(runs_dir, "unimib_real_tcn_no_reconstruction_seed{seed}", "macro_f1"),
            "point_0.6_linear_macro_f1": "not applicable",
            "block_0.6_linear_macro_f1": _missing_metric(
                _load_csv(runs_dir / "unimib_real_tcn_no_reconstruction_3seed_summary" / "missingness_mean_std.csv"),
                "block",
                "0.6",
                "macro_f1",
            ),
            "mixed_0.6_linear_macro_f1": _missing_metric(
                _load_csv(runs_dir / "unimib_real_tcn_no_reconstruction_3seed_summary" / "missingness_mean_std.csv"),
                "mixed",
                "0.6",
                "macro_f1",
            ),
            "note": "Reference main model; high-missingness cells are 3-seed mean/std.",
        }
    )
    return rows


def build_class_tradeoff(runs_dir: Path) -> list[dict[str, Any]]:
    mixed03 = _load_csv(runs_dir / "analysis_no_recon_mixed03_3seed_summary" / "per_class_mean_std.csv")
    mixed06 = _load_csv(runs_dir / "analysis_no_recon_mixed06_3seed_summary" / "per_class_mean_std.csv")
    by_name03 = {row["class_name"]: row for row in mixed03}
    by_name06 = {row["class_name"]: row for row in mixed06}

    rows: list[dict[str, Any]] = []
    for class_name in TRADEOFF_CLASSES:
        row03 = by_name03[class_name]
        row06 = by_name06[class_name]
        rows.append(
            {
                "class_id": row06["class_id"],
                "class_name": class_name,
                "group": row06["group"],
                "mixed_0.3_f1": _fmt_pm(float(row03["f1_mean"]), float(row03["f1_std"])),
                "mixed_0.6_f1": _fmt_pm(float(row06["f1_mean"]), float(row06["f1_std"])),
                "mixed_0.6_recall": _fmt_pm(float(row06["recall_mean"]), float(row06["recall_std"])),
                "paper_role": _class_role(class_name),
            }
        )
    return rows


def build_calibrated_tcn_clean_test(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model_id, model_name, seed_pattern, _ in CALIBRATED_MODEL_SPECS:
        summaries = [_load_json(runs_dir / seed_pattern.format(seed=seed) / "test_metrics.json") for seed in SEEDS]
        row: dict[str, Any] = {
            "model_id": model_id,
            "model": model_name,
            "evaluation": "clean test",
        }
        for metric in METRIC_COLUMNS:
            values = [float(summary[metric]) for summary in summaries]
            row[metric] = _fmt_pm(mean(values), _std(values))
        row["note"] = "3 seeds: 35/42/118; calibrated protocol."
        rows.append(row)
    return rows


def build_calibrated_high_missing_robustness(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model_id, model_name, _, summary_dir in CALIBRATED_MODEL_SPECS:
        summary_rows = _load_csv(runs_dir / summary_dir / "missingness_mean_std.csv")
        rows.append(
            {
                "model_id": model_id,
                "model": model_name,
                "mixed_0.6_macro_f1": _missing_metric(summary_rows, "mixed", "0.6", "macro_f1"),
                "block_0.6_macro_f1": _missing_metric(summary_rows, "block", "0.6", "macro_f1"),
                "point_0.6_macro_f1": _missing_metric(summary_rows, "point", "0.6", "macro_f1"),
                "mixed_0.6_fall_recall": _missing_metric(summary_rows, "mixed", "0.6", "fall_recall"),
                "block_0.6_fall_recall": _missing_metric(summary_rows, "block", "0.6", "fall_recall"),
                "point_0.6_fall_recall": _missing_metric(summary_rows, "point", "0.6", "fall_recall"),
            }
        )
    return rows


def build_calibrated_baseline_comparison(runs_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for _, baseline_name, baseline_dir in CALIBRATED_BASELINE_SPECS:
        baseline_rows = _load_csv(runs_dir / baseline_dir / "baseline_metrics.csv")
        best = max(baseline_rows, key=lambda row: float(row["macro_f1"]))
        rows.append(
            {
                "baseline": baseline_name,
                "best_setting": f"{best['kind']} {best['rate']} {best['imputation']}",
                "best_macro_f1": _fmt_float(best["macro_f1"]),
                "mixed_0.6_linear_macro_f1": _baseline_metric(baseline_rows, "mixed", "0.6", "linear", "macro_f1"),
                "block_0.6_linear_macro_f1": _baseline_metric(baseline_rows, "block", "0.6", "linear", "macro_f1"),
                "point_0.6_linear_macro_f1": _baseline_metric(baseline_rows, "point", "0.6", "linear", "macro_f1"),
                "note": "Single split calibrated baseline reference, not 3-seed mean/std.",
            }
        )
    rows.append(
        {
            "baseline": "no-reconstruction calibrated TCN",
            "best_setting": "clean test, 3 seeds",
            "best_macro_f1": _complete_metric(
                runs_dir,
                "unimib_real_tcn_no_reconstruction_calibrated_seed{seed}",
                "macro_f1",
            ),
            "mixed_0.6_linear_macro_f1": _missing_metric(
                _load_csv(
                    runs_dir
                    / "unimib_real_tcn_no_reconstruction_calibrated_3seed_summary"
                    / "missingness_mean_std.csv"
                ),
                "mixed",
                "0.6",
                "macro_f1",
            ),
            "block_0.6_linear_macro_f1": _missing_metric(
                _load_csv(
                    runs_dir
                    / "unimib_real_tcn_no_reconstruction_calibrated_3seed_summary"
                    / "missingness_mean_std.csv"
                ),
                "block",
                "0.6",
                "macro_f1",
            ),
            "point_0.6_linear_macro_f1": _missing_metric(
                _load_csv(
                    runs_dir
                    / "unimib_real_tcn_no_reconstruction_calibrated_3seed_summary"
                    / "missingness_mean_std.csv"
                ),
                "point",
                "0.6",
                "macro_f1",
            ),
            "note": "Reference calibrated TCN; high-missingness cells are 3-seed mean/std.",
        }
    )
    return rows


def build_calibrated_class_tradeoff(runs_dir: Path) -> list[dict[str, Any]]:
    mixed03 = _load_csv(runs_dir / "analysis_no_recon_calibrated_mixed03_3seed_summary" / "per_class_mean_std.csv")
    mixed06 = _load_csv(runs_dir / "analysis_no_recon_calibrated_mixed06_3seed_summary" / "per_class_mean_std.csv")
    by_name03 = {row["class_name"]: row for row in mixed03}
    by_name06 = {row["class_name"]: row for row in mixed06}

    rows: list[dict[str, Any]] = []
    for class_name in CALIBRATED_TRADEOFF_CLASSES:
        row03 = by_name03[class_name]
        row06 = by_name06[class_name]
        rows.append(
            {
                "class_id": row06["class_id"],
                "class_name": class_name,
                "group": row06["group"],
                "mixed_0.3_f1": _fmt_pm(float(row03["f1_mean"]), float(row03["f1_std"])),
                "mixed_0.6_f1": _fmt_pm(float(row06["f1_mean"]), float(row06["f1_std"])),
                "mixed_0.6_recall": _fmt_pm(float(row06["recall_mean"]), float(row06["recall_std"])),
                "paper_role": _class_role(class_name),
            }
        )
    return rows


def write_tables(output_dir: Path, tables: dict[str, list[dict[str, Any]]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict[str, Any]] = {}
    latex_dir = output_dir / "latex"
    latex_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        csv_path = output_dir / f"{name}.csv"
        md_path = output_dir / f"{name}.md"
        latex_path = latex_dir / f"{name}.tex"
        save_csv(csv_path, rows)
        md_path.write_text(_markdown_table(rows), encoding="utf-8")
        latex_path.write_text(_latex_table(name, rows), encoding="utf-8")
        manifest[name] = {
            "csv": str(csv_path),
            "markdown": str(md_path),
            "latex": str(latex_path),
            "rows": len(rows),
        }
    save_json(output_dir / "manifest.json", manifest)


def _load_json(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _load_csv(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _std(values: list[float]) -> float:
    return stdev(values) if len(values) > 1 else 0.0


def _fmt_pm(value: float, spread: float) -> str:
    return f"{value:.4f} ± {spread:.4f}"


def _fmt_float(value: str | float) -> str:
    return f"{float(value):.4f}"


def _missing_metric(rows: list[dict[str, str]], kind: str, rate: str, metric: str) -> str:
    for row in rows:
        if row["kind"] == kind and float(row["rate"]) == float(rate):
            return _fmt_pm(float(row[f"{metric}_mean"]), float(row[f"{metric}_std"]))
    raise ValueError(f"missing summary row for {kind} {rate} {metric}")


def _baseline_metric(rows: list[dict[str, str]], kind: str, rate: str, imputation: str, metric: str) -> str:
    for row in rows:
        if row["kind"] == kind and float(row["rate"]) == float(rate) and row["imputation"] == imputation:
            return _fmt_float(row[metric])
    raise ValueError(f"missing baseline row for {kind} {rate} {imputation} {metric}")


def _complete_metric(runs_dir: Path, seed_pattern: str, metric: str) -> str:
    values = [
        float(_load_json(runs_dir / seed_pattern.format(seed=seed) / "test_metrics.json")[metric]) for seed in SEEDS
    ]
    return _fmt_pm(mean(values), _std(values))


def _best_baseline_row(path: Path) -> dict[str, str]:
    rows = _load_csv(path)
    return max(rows, key=lambda row: float(row["macro_f1"]))


def _class_role(class_name: str) -> str:
    if class_name in {"falling_obstacle", "falling_syncope", "falling_left"}:
        return "重点解释的下降或不稳定跌倒细类"
    if class_name.startswith("falling"):
        return "高缺失下较弱跌倒细类"
    return "高缺失下保持较稳的 ADL 类"


def _markdown_table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "\n"
    headers = list(rows[0].keys())
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(header, "")) for header in headers) + " |")
    return "\n".join(lines) + "\n"


def _latex_table(name: str, rows: list[dict[str, Any]]) -> str:
    spec = LATEX_TABLE_SPECS[name]
    columns = spec["columns"]
    align = "l" + "c" * (len(columns) - 1)
    header = " & ".join(_latex_escape(label) for _, label in columns) + r" \\"
    body = []
    for row in rows:
        body.append(" & ".join(_latex_cell(row.get(key, "")) for key, _ in columns) + r" \\")
    return "\n".join(
        [
            r"\begin{table*}[t]",
            r"\centering",
            rf"\caption{{{spec['caption']}}}",
            rf"\label{{{spec['label']}}}",
            r"\resizebox{\textwidth}{!}{%",
            rf"\begin{{tabular}}{{{align}}}",
            r"\hline",
            header,
            r"\hline",
            *body,
            r"\hline",
            r"\end{tabular}%",
            r"}",
            r"\end{table*}",
            "",
        ]
    )


def _latex_cell(value: Any) -> str:
    text = str(value)
    if "±" in text:
        parts = [part.strip() for part in text.split("±", maxsplit=1)]
        return rf"{_latex_escape(parts[0])} $\pm$ {_latex_escape(parts[1])}"
    return _latex_escape(text)


def _latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


if __name__ == "__main__":
    main()
