"""Classical imputation-plus-classifier baselines."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from .data import apply_standardization, load_unimib_mat, standardize_train_stats, synthetic_unimib_like
from .imputation import flatten_windows, impute
from .metrics import classification_metrics
from .missingness import MissingnessConfig, apply_missingness
from .missingness_seeds import missingness_eval_seed
from .splits import make_split_indices
from .utils import load_config, save_csv, save_json, set_seed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/unimib_tcn.yaml"))
    parser.add_argument("--data", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=Path("runs/baselines"))
    parser.add_argument("--classifier", choices=["logreg", "rf"], default="rf")
    parser.add_argument("--limit-runs", type=int, help="Optional smoke-test limit for kind/rate/method combinations.")
    args = parser.parse_args()

    config = load_config(args.config)
    seed = int(config.get("seed", 42))
    set_seed(seed)
    data = synthetic_unimib_like(seed=seed) if args.synthetic else load_unimib_mat(args.data)

    train_idx, _, test_idx = make_split_indices(
        data.y,
        data.subjects,
        strategy=config.get("split", {}).get("strategy", "subject_group"),
        test_size=float(config.get("split", {}).get("test_size", 0.2)),
        val_size=float(config.get("split", {}).get("val_size", 0.15)),
        seed=seed,
    )
    mean, std = standardize_train_stats(data.x[train_idx])
    x = apply_standardization(data.x, mean, std)
    train_channel_mean = x[train_idx].mean(axis=(0, 1), keepdims=True)

    eval_cfg = config.get("evaluation", {})
    kinds = eval_cfg.get("missing_kinds", ["point", "block", "channel", "mixed"])
    rates = eval_cfg.get("missing_rates", [0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
    methods = ["zero", "mean", "linear"]
    rows: list[dict[str, float | str]] = []

    for kind in kinds:
        for rate in rates:
            missing_cfg = MissingnessConfig(kind=kind, rate=float(rate), **_missingness_kwargs(config))
            missing_seed = missingness_eval_seed(seed, kind, float(rate))
            x_train_missing, train_mask = apply_missingness(x[train_idx], missing_cfg, seed=missing_seed)
            x_test_missing, test_mask = apply_missingness(x[test_idx], missing_cfg, seed=missing_seed + 1)
            for method in methods:
                if args.limit_runs is not None and len(rows) >= args.limit_runs:
                    _write_rows(args.output_dir, rows)
                    return
                x_train_imp = impute(x_train_missing, train_mask, method, train_channel_mean)
                x_test_imp = impute(x_test_missing, test_mask, method, train_channel_mean)
                clf = _make_classifier(args.classifier, seed)
                clf.fit(flatten_windows(x_train_imp), data.y[train_idx])
                pred = clf.predict(flatten_windows(x_test_imp))
                row = {
                    "classifier": args.classifier,
                    "imputation": method,
                    "kind": kind,
                    "rate": float(rate),
                    "protocol": missing_cfg.protocol,
                    "missing_seed": missing_seed,
                    "test_missing_seed": missing_seed + 1,
                    **classification_metrics(data.y[test_idx], pred),
                }
                rows.append(row)
                print(row)

    _write_rows(args.output_dir, rows)


def _make_classifier(name: str, seed: int):
    if name == "logreg":
        return LogisticRegression(max_iter=1000, n_jobs=None, random_state=seed)
    if name == "rf":
        return RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=seed, n_jobs=-1)
    raise ValueError(name)


def _write_rows(output_dir: Path, rows: list[dict[str, float | str]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    save_json(output_dir / "baseline_metrics.json", rows)
    save_csv(output_dir / "baseline_metrics.csv", rows)


def _missingness_kwargs(config: dict) -> dict[str, int | str]:
    missing = config.get("missingness", {})
    return {
        "block_min": int(missing.get("block_min", 8)),
        "block_max": int(missing.get("block_max", 35)),
        "protocol": str(missing.get("protocol", "legacy")),
    }


if __name__ == "__main__":
    main()
