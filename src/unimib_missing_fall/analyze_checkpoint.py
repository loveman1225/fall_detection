"""Detailed per-class analysis for a trained checkpoint."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import precision_recall_fscore_support
from torch.utils.data import DataLoader

from .data import FALL_CLASS_IDS, FallDataset, apply_standardization, load_unimib_mat, synthetic_unimib_like
from .metrics import classification_metrics, confusion_matrix_list
from .missingness import MissingnessConfig, apply_missingness
from .missingness_seeds import missingness_eval_seed
from .models import build_model
from .splits import make_split_indices
from .utils import device_from_arg, save_csv, save_json, set_seed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--device", type=str)
    parser.add_argument("--missing-kind", type=str, help="Override missingness kind from checkpoint config.")
    parser.add_argument("--missing-rate", type=float, help="Override missingness rate from checkpoint config.")
    parser.add_argument(
        "--missing-seed-base",
        type=int,
        help="Base seed for deterministic missingness masks. Defaults to the checkpoint seed.",
    )
    args = parser.parse_args()

    device = device_from_arg(args.device)
    checkpoint = torch.load(args.checkpoint, map_location=device, weights_only=False)
    config = checkpoint["config"]
    config["model"].setdefault("name", "masked_tcn")
    seed = int(config.get("seed", 42))
    set_seed(seed)

    if args.synthetic:
        data = synthetic_unimib_like(seed=seed)
    elif args.data:
        data = load_unimib_mat(args.data)
    else:
        raise SystemExit("provide --data path or use --synthetic")

    _, _, test_idx = make_split_indices(
        data.y,
        data.subjects,
        strategy=config.get("split", {}).get("strategy", "subject_group"),
        test_size=float(config.get("split", {}).get("test_size", 0.2)),
        val_size=float(config.get("split", {}).get("val_size", 0.15)),
        seed=seed,
    )
    x = apply_standardization(data.x, checkpoint["mean"], checkpoint["std"])
    loader = DataLoader(FallDataset(x[test_idx], data.y[test_idx]), batch_size=int(config["train"]["batch_size"]))

    model = build_model(config).to(device)
    model.load_state_dict(checkpoint["model_state"])
    model.eval()

    missing_cfg = _missing_config(config, args.missing_kind, args.missing_rate)
    missing_seed_base = int(args.missing_seed_base if args.missing_seed_base is not None else seed)
    missing_seed = missingness_eval_seed(missing_seed_base, missing_cfg.kind, missing_cfg.rate)
    y_true, y_pred = _predict(model, loader, missing_cfg, device, missing_seed)
    num_classes = int(config.get("num_classes", int(data.y.max()) + 1))
    class_names = data.class_names or tuple(str(i) for i in range(num_classes))
    per_class_rows = _per_class_rows(y_true, y_pred, class_names, num_classes)
    confusion = confusion_matrix_list(y_true, y_pred, num_classes)
    confusion_rows = _confusion_rows(confusion, class_names)
    metrics = {
        "checkpoint": str(args.checkpoint),
        "missing_kind": missing_cfg.kind,
        "missing_rate": missing_cfg.rate,
        "missing_protocol": missing_cfg.protocol,
        "missing_seed_base": missing_seed_base,
        "missing_seed": missing_seed,
        **classification_metrics(y_true, y_pred),
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_json(args.output_dir / "metrics.json", metrics)
    save_csv(args.output_dir / "per_class_metrics.csv", per_class_rows)
    save_json(args.output_dir / "per_class_metrics.json", per_class_rows)
    save_csv(args.output_dir / "confusion_matrix.csv", confusion_rows)
    save_json(args.output_dir / "confusion_matrix.json", confusion)
    print(metrics)


def _missing_config(config: dict, kind: str | None, rate: float | None) -> MissingnessConfig:
    missing = config.get("missingness", {})
    return MissingnessConfig(
        kind=kind or missing.get("kind", "mixed"),
        rate=float(rate if rate is not None else missing.get("rate", 0.3)),
        block_min=int(missing.get("block_min", 8)),
        block_max=int(missing.get("block_max", 35)),
        protocol=str(missing.get("protocol", "legacy")),
    )


@torch.no_grad()
def _predict(
    model: torch.nn.Module,
    loader: DataLoader,
    missing_cfg: MissingnessConfig,
    device: torch.device,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    preds: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for batch_idx, (x, y) in enumerate(loader):
        x_missing, mask = apply_missingness(x.numpy(), missing_cfg, seed=seed + batch_idx)
        outputs = model(torch.from_numpy(x_missing).to(device), torch.from_numpy(mask).to(device))
        preds.append(outputs["logits"].argmax(dim=1).cpu().numpy())
        labels.append(y.numpy())
    return np.concatenate(labels), np.concatenate(preds)


def _per_class_rows(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: tuple[str, ...],
    num_classes: int,
) -> list[dict[str, float | int | str]]:
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=list(range(num_classes)),
        zero_division=0,
    )
    rows: list[dict[str, float | int | str]] = []
    for class_id in range(num_classes):
        rows.append(
            {
                "class_id": class_id,
                "class_name": class_names[class_id] if class_id < len(class_names) else str(class_id),
                "group": "fall" if class_id in FALL_CLASS_IDS else "adl",
                "precision": float(precision[class_id]),
                "recall": float(recall[class_id]),
                "f1": float(f1[class_id]),
                "support": int(support[class_id]),
            }
        )
    return rows


def _confusion_rows(confusion: list[list[int]], class_names: tuple[str, ...]) -> list[dict[str, int | str]]:
    rows: list[dict[str, int | str]] = []
    for class_id, row_values in enumerate(confusion):
        row: dict[str, int | str] = {
            "true_class_id": class_id,
            "true_class_name": class_names[class_id] if class_id < len(class_names) else str(class_id),
        }
        for pred_id, value in enumerate(row_values):
            row[f"pred_{pred_id}"] = int(value)
        rows.append(row)
    return rows


if __name__ == "__main__":
    main()
