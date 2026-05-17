"""Inspect confidence-map statistics for a confidence-guided checkpoint."""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from .data import FallDataset, apply_standardization, load_unimib_mat, synthetic_unimib_like
from .missingness import MissingnessConfig, apply_missingness
from .models import build_model
from .splits import make_split_indices
from .utils import device_from_arg, save_json, set_seed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=Path("runs/confidence_inspection"))
    parser.add_argument("--device", type=str)
    parser.add_argument("--max-batches", type=int, default=8)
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
    missing_cfg = MissingnessConfig(**config.get("missingness", {}))

    totals = {
        "observed_conf_sum": 0.0,
        "observed_count": 0.0,
        "missing_conf_sum": 0.0,
        "missing_prior_sum": 0.0,
        "missing_count": 0.0,
        "confidence_min": 1.0,
        "confidence_max": 0.0,
        "batches": 0,
    }
    with torch.no_grad():
        for batch_idx, (batch_x, _) in enumerate(loader):
            if batch_idx >= args.max_batches:
                break
            x_missing, mask = apply_missingness(batch_x.numpy(), missing_cfg, seed=seed + batch_idx)
            outputs = model(torch.from_numpy(x_missing).to(device), torch.from_numpy(mask).to(device))
            if "confidence_map" not in outputs:
                raise SystemExit("checkpoint model does not output confidence_map")
            confidence = outputs["confidence_map"]
            prior = outputs["prior_confidence"]
            mask_t = torch.from_numpy(mask).to(device)
            missing = 1.0 - mask_t
            totals["observed_conf_sum"] += float((confidence * mask_t).sum().item())
            totals["observed_count"] += float(mask_t.sum().item())
            totals["missing_conf_sum"] += float((confidence * missing).sum().item())
            totals["missing_prior_sum"] += float((prior * missing).sum().item())
            totals["missing_count"] += float(missing.sum().item())
            totals["confidence_min"] = min(totals["confidence_min"], float(confidence.min().item()))
            totals["confidence_max"] = max(totals["confidence_max"], float(confidence.max().item()))
            totals["batches"] += 1

    summary = {
        "observed_confidence_mean": totals["observed_conf_sum"] / max(1.0, totals["observed_count"]),
        "missing_confidence_mean": totals["missing_conf_sum"] / max(1.0, totals["missing_count"]),
        "missing_prior_mean": totals["missing_prior_sum"] / max(1.0, totals["missing_count"]),
        "confidence_min": totals["confidence_min"],
        "confidence_max": totals["confidence_max"],
        "batches": int(totals["batches"]),
        "missingness": config.get("missingness", {}),
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_json(args.output_dir / "confidence_summary.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
